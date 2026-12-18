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

from modules.process.scheduler.tests.support import Signal

from modules.process.scheduler.tests.support import Manual_Scheduler, register, dispatch, refresh

from modules.process.scheduler.primitive.weight import Weight, Weight_Unset, checked_weight
from modules.process.scheduler.scheduler import (
    Cooperative_Worker, Generator_Work_Unit, Scheduler, Work_Unit_State,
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



class BoundsTests(unittest.TestCase):
    def setUp(self):
        self.clock = Clock()
        self.scheduler = Manual_Scheduler(clock=self.clock.monotonic, wall_clock=self.clock.now)
        self.worker = Cooperative_Worker("cpu")
        self.scheduler.RegisterWorker(self.worker)

    def test_weight_mutators_validate_without_changing_on_failure(self):
        weight = Weight()
        self.assertIsNone(weight.SetLowest())
        self.assertEqual(checked_weight(weight), 0)
        self.assertIsNone(weight.SetHighest())
        self.assertEqual(checked_weight(weight), 255)
        self.assertIsNone(weight.Set(42))
        self.assertTrue(weight.IsHigher(Weight(41)))
        self.assertIsNone(weight.Set(0))
        self.assertEqual(checked_weight(weight), 0)
        self.assertIsNotNone(weight.Set(256))
        self.assertEqual(checked_weight(weight), 0)
        self.assertEqual(Weight_Unset, -1)
        with self.assertRaises(ValueError):
            checked_weight(Weight_Unset)

    def test_unset_weight_is_not_admitted_as_a_band(self):
        with self.assertRaises(ValueError):
            Generator_Work_Unit(lambda: iter([]), Weight_Unset)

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

    def test_waiting_bound_sets_the_coordinator_wakeup(self):
        signal = Signal()
        def work():
            yield signal
            return "done"
        unit = Generator_Work_Unit(work, 4, timeout=timedelta(seconds=5), clock=self.clock.monotonic)
        self.scheduler.RegisterWork(unit)
        dispatch(self.scheduler, self.worker, 1)
        self.assertEqual(unit.GetWorkUnitState(), Work_Unit_State.Waiting)
        self.assertGreater(self.scheduler._next_wait_timeout(), 0)
        self.assertLessEqual(self.scheduler._next_wait_timeout(), 5)

    def test_deadline_expires_before_assignment(self):
        seen = []

        def work():
            seen.append(True)
            yield

        unit = Generator_Work_Unit(work, 4)
        register(self.scheduler, unit, self.clock.now() + timedelta(seconds=2), None)
        self.clock.advance(3)
        self.assertTrue(dispatch(self.scheduler, self.worker, 1))
        self.assertEqual(unit.GetWorkUnitState(), Work_Unit_State.Failed)
        self.assertIsInstance(unit._failure, TimeoutError)
        self.assertEqual(seen, [])

    def test_timeout_starts_at_assignment_and_includes_waits(self):
        signal = Signal()

        def work():
            yield signal
            yield

        unit = Generator_Work_Unit(work, 4)
        register(self.scheduler, unit, None, timedelta(seconds=3))
        self.clock.advance(20)
        dispatch(self.scheduler, self.worker, 1)
        self.clock.advance(3)
        refresh(self.scheduler, unit.GetWorkUnitIdentifier())
        dispatch(self.scheduler, self.worker, 1)
        self.assertEqual(unit.GetWorkUnitState(), Work_Unit_State.Failed)
        self.assertIsInstance(unit._failure, TimeoutError)

    def test_invalid_bounds_do_not_register_work(self):
        unit = Generator_Work_Unit(lambda: iter([]), 4)
        with self.assertRaises(ValueError):
            register(self.scheduler, unit, self.clock.now(), timedelta(seconds=-1))
        unit = Generator_Work_Unit(lambda: iter([]), 4)
        self.scheduler.RegisterWork(unit)
        for value in (0, -1, True, float("inf")):
            with self.assertRaises(ValueError):
                dispatch(self.scheduler, self.worker, value)


if __name__ == "__main__":
    unittest.main()
