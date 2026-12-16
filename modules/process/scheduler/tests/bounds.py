# For license and copyright information please see the LEGAL file in the code repository
"""Expectations for scheduler bounds and primitive values."""
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from threading import Event

BUDGET_SECONDS = 10

TOP = next(path for path in Path(__file__).resolve().parents if (path / "modules").is_dir())
sys.path.insert(0, str(TOP))

from modules.process.scheduler.primitive.weight import Weight, checked_weight
from modules.process.scheduler.scheduler import (
    Execution_Failed, Execution_Ready, Generator_Work_Unit, Generator_Worker, Scheduler,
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
        self.scheduler = Scheduler(clock=self.clock.monotonic, wall_clock=self.clock.now)
        self.addCleanup(self.scheduler.Close)
        self.worker = Generator_Worker(self.clock.monotonic)

    def test_state_predicates_are_exclusive(self):
        from modules.process.scheduler.primitive.execution_state import Execution_State
        predicates = ("IsReady", "IsAssigned", "IsRunning", "IsWaiting",
                      "IsCompleted", "IsFailed", "IsIndeterminate")
        for state in Execution_State:
            self.assertEqual(sum(getattr(state, name)() for name in predicates), 1)
            self.assertTrue(getattr(state, "Is" + state.name)())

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

    def test_weight_is_captured_when_submitted(self):
        seen = []

        def work(name):
            seen.append(name)
            yield

        weight = Weight(1)
        self.scheduler.SubmitWork(Generator_Work_Unit(lambda: work("first")), weight)
        weight.SetHighest()
        self.scheduler.SubmitWork(Generator_Work_Unit(lambda: work("second")), 2)
        self.scheduler.RunNextCooperatively(self.worker, 1)
        self.assertEqual(seen, ["second"])

    def test_slice_is_capped_by_the_earliest_bound(self):
        class RecordingWorker(Generator_Worker):
            def RunSlice(self, assignment, slice):
                self.slice = slice
                return super().RunSlice(assignment, slice)

        def work():
            yield

        unit = Generator_Work_Unit(work)
        unit.SetDeadline(self.clock.now() + timedelta(seconds=2))
        unit.SetTimeout(timedelta(seconds=5))
        self.scheduler.SubmitWork(unit, 4)
        worker = RecordingWorker(self.clock.monotonic)
        self.scheduler.RunNextCooperatively(worker, 10)
        self.assertEqual(worker.slice, 2)

    def test_deadline_expires_before_first_assignment_and_snapshot_is_stable(self):
        seen = []

        def work():
            seen.append(True)
            yield

        unit = Generator_Work_Unit(work)
        self.assertIsNone(unit.SetDeadline(self.clock.now() + timedelta(seconds=2)))
        execution, error = self.scheduler.SubmitWork(unit, 4)
        self.assertIsNone(error)
        unit.ClearDeadline()
        self.clock.advance(3)
        self.assertEqual(self.scheduler.RunNextCooperatively(self.worker, 1), (True, None))
        self.assertEqual(execution.GetExecutionState(), Execution_Failed)
        self.assertIsInstance(execution.GetExecutionFailure(), TimeoutError)
        self.assertEqual(seen, [])

    def test_timeout_starts_at_assignment_and_expires_while_waiting(self):
        signal = Signal()

        def work():
            yield signal
            yield

        unit = Generator_Work_Unit(work)
        self.assertIsNone(unit.SetTimeout(timedelta(seconds=3)))
        execution, error = self.scheduler.SubmitWork(unit, 4)
        self.assertIsNone(error)
        self.clock.advance(20)
        self.assertEqual(self.scheduler.RunNextCooperatively(self.worker, 1), (True, None))
        self.clock.advance(3)
        self.assertIsNone(self.scheduler.ReconsiderExecution(execution))
        self.assertEqual(execution.GetExecutionState(), Execution_Failed)
        self.assertIsInstance(execution.GetExecutionFailure(), TimeoutError)

    def test_earlier_bound_wins_and_invalid_configuration_is_unchanged(self):
        def work():
            yield
            yield

        unit = Generator_Work_Unit(work)
        deadline = self.clock.now() + timedelta(seconds=2)
        self.assertIsNone(unit.SetDeadline(deadline))
        self.assertIsNone(unit.SetTimeout(timedelta(seconds=10)))
        self.assertIsNotNone(unit.SetTimeout(timedelta(seconds=-1)))
        self.assertEqual(unit.GetTimeout(), (timedelta(seconds=10), True))
        execution, error = self.scheduler.SubmitWork(unit, 4)
        self.assertIsNone(error)
        self.clock.advance(2)
        self.scheduler.RunNextCooperatively(self.worker, 1)
        self.assertEqual(execution.GetExecutionState(), Execution_Failed)


if __name__ == "__main__":
    unittest.main()
