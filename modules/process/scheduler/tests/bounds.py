# For license and copyright information please see the LEGAL file in the code repository
"""Unit expectations for scheduler bounds and primitive values."""
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from threading import Event

BUDGET_SECONDS = 10
TOP = next(path for path in Path(__file__).resolve().parents if (path / "modules").is_dir())
sys.path.insert(0, str(TOP))

from modules.process.scheduler.tests.support import requirements

from modules.process.scheduler.tests.support import Manual_Scheduler, register, dispatch, refresh

from modules.process.scheduler.primitive.weight import Weight, checked_weight
from modules.process.scheduler.scheduler import (
    Cooperative_Worker, Generator_Work_Unit, Scheduler, Work_State,
)


class Clock:
    def __init__(self):
        self.elapsed = 0.0
        self.origin = datetime(2026, 1, 1, tzinfo=timezone.utc)

    def monotonic(self):
        return self.elapsed

    def now(self):
        return self.origin + timedelta(seconds=self.elapsed)

    def advance(self, seconds):
        self.elapsed += seconds


class Signal:
    def __init__(self):
        self.event = Event()

    def IsReady(self):
        return self.event.is_set()


class BoundsTests(unittest.TestCase):
    def setUp(self):
        self.clock = Clock()
        self.scheduler = Manual_Scheduler(clock=self.clock.monotonic, wall_clock=self.clock.now)
        self.worker = Cooperative_Worker("cpu")
        self.scheduler.RegisterWorker(self.worker)

    def test_weight_mutators_validate_without_changing_on_failure(self):
        weight = Weight()
        self.assertIsNone(weight.SetLowest())
        self.assertEqual(checked_weight(weight), 1)
        self.assertIsNone(weight.SetHighest())
        self.assertEqual(checked_weight(weight), 255)
        self.assertIsNone(weight.Set(42))
        self.assertTrue(weight.IsHigher(Weight(41)))
        self.assertIsNotNone(weight.Set(0))
        self.assertEqual(checked_weight(weight), 42)

    def test_weight_is_captured_at_unit_creation(self):
        seen = []

        def work(name):
            seen.append(name)
            yield

        weight = Weight(1)
        first = Generator_Work_Unit(lambda: work("first"), weight)
        weight.SetHighest()
        self.scheduler.RegisterWork(first)
        self.scheduler.RegisterWork(Generator_Work_Unit(lambda: work("second"), 2))
        dispatch(self.scheduler, self.worker, 1)
        self.assertEqual(seen, ["second"])

    def test_deadline_expires_before_assignment(self):
        seen = []

        def work():
            seen.append(True)
            yield

        unit = Generator_Work_Unit(work, 4)
        register(self.scheduler, unit, requirements(), self.clock.now() + timedelta(seconds=2), None)
        self.clock.advance(3)
        self.assertTrue(dispatch(self.scheduler, self.worker, 1))
        self.assertEqual(unit.GetWorkState(), Work_State.Failed)
        self.assertIsInstance(unit._failure, TimeoutError)
        self.assertEqual(seen, [])

    def test_timeout_starts_at_assignment_and_includes_waits(self):
        signal = Signal()

        def work():
            yield signal
            yield

        unit = Generator_Work_Unit(work, 4)
        register(self.scheduler, unit, requirements(), None, timedelta(seconds=3))
        self.clock.advance(20)
        dispatch(self.scheduler, self.worker, 1)
        self.clock.advance(3)
        refresh(self.scheduler, unit.GetWorkUnitIdentifier())
        dispatch(self.scheduler, self.worker, 1)
        self.assertEqual(unit.GetWorkState(), Work_State.Failed)
        self.assertIsInstance(unit._failure, TimeoutError)

    def test_invalid_bounds_do_not_register_work(self):
        unit = Generator_Work_Unit(lambda: iter([]), 4)
        with self.assertRaises(ValueError):
            register(self.scheduler, unit, requirements(), self.clock.now(), timedelta(seconds=-1))
        unit = Generator_Work_Unit(lambda: iter([]), 4)
        self.scheduler.RegisterWork(unit)
        for value in (0, -1, True, float("inf")):
            with self.assertRaises(ValueError):
                dispatch(self.scheduler, self.worker, value)


if __name__ == "__main__":
    unittest.main()
