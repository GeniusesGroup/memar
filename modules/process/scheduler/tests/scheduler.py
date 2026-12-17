# For license and copyright information please see the LEGAL file in the code repository
"""Unit expectations for cooperative scheduling and exclusive claims."""
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Event

BUDGET_SECONDS = 10
TOP = next(path for path in Path(__file__).resolve().parents if (path / "modules").is_dir())
sys.path.insert(0, str(TOP))

from modules.process.scheduler.tests.support import Manual_Scheduler, register, dispatch, refresh

from modules.process.scheduler.scheduler import (
    Cooperative_Worker, Generator_Work_Unit, Scheduler, Work_Assignment, Work_State,
)


class Clock:
    def __init__(self):
        self.now = 0

    def __call__(self):
        return self.now

    def advance(self, duration):
        self.now += duration


class Signal:
    def __init__(self):
        self.ready = Event()

    def IsReady(self):
        return self.ready.is_set()


class SchedulerTests(unittest.TestCase):
    def setUp(self):
        self.clock = Clock()
        self.scheduler = Manual_Scheduler(clock=self.clock)
        self.worker = Cooperative_Worker("cpu")
        self.scheduler.RegisterWorker(self.worker)

    def test_expiry_preserves_progress_and_requeues_by_weight(self):
        seen = []

        def work(name):
            for index in range(2):
                seen.append((name, index))
                self.clock.advance(1)
                yield
            return name

        low = Generator_Work_Unit(lambda: work("low"), 1, self.clock)
        high = Generator_Work_Unit(lambda: work("high"), 5, self.clock)
        self.scheduler.RegisterWork(low)
        self.scheduler.RegisterWork(high)
        dispatch(self.scheduler, self.worker, 1)
        self.assertEqual(high.GetWorkState(), Work_State.Ready)
        while dispatch(self.scheduler, self.worker, 1):
            pass
        self.assertEqual(seen, [("high", 0), ("high", 1), ("low", 0), ("low", 1)])
        self.assertEqual(high.GetResult(), "high")
        self.assertEqual(low.GetResult(), "low")

    def test_wait_signal_before_and_after_registration(self):
        for early in (True, False):
            signal = Signal()
            if early:
                signal.ready.set()

            def work():
                yield signal
                return "done"

            unit = Generator_Work_Unit(work, 4)
            self.scheduler.RegisterWork(unit)
            dispatch(self.scheduler, self.worker, 1)
            self.assertEqual(unit.GetWorkState(), Work_State.Waiting)
            signal.ready.set()
            with ThreadPoolExecutor(max_workers=4) as pool:
                list(pool.map(lambda _: refresh(self.scheduler, unit.GetWorkUnitIdentifier()), range(8)))
            dispatch(self.scheduler, self.worker, 1)
            self.assertEqual(unit.GetResult(), "done")
            self.assertFalse(dispatch(self.scheduler, self.worker, 1))

    def test_assignment_cannot_be_forged_or_reused(self):
        unit = Generator_Work_Unit(lambda: iter([]), 4)
        self.scheduler.RegisterWork(unit)
        with self.assertRaises(ValueError):
            unit.Resume(Work_Assignment(unit, "cpu"), "cpu")
        dispatch(self.scheduler, self.worker, 1)
        with self.assertRaises(ValueError):
            unit.Resume(Work_Assignment(unit, "cpu"), "cpu")

    def test_worker_failure_quarantines_claim(self):
        class BrokenWorker(Cooperative_Worker):
            def ExecuteWork(self, unit, assignment):
                raise RuntimeError("worker lost")

        worker = BrokenWorker("broken")
        self.scheduler.RegisterWorker(worker)
        unit = Generator_Work_Unit(lambda: iter([]), 4)
        self.scheduler.RegisterWork(unit)
        with self.assertRaises(RuntimeError):
            dispatch(self.scheduler, worker, 1)
        self.assertEqual(unit.GetWorkState(), Work_State.Indeterminate)
        with self.assertRaises(ValueError):
            self.scheduler.UnregisterWorker("broken")
        self.assertFalse(dispatch(self.scheduler, self.worker, 1))

    def test_factory_failure_is_work_failure(self):
        unit = Generator_Work_Unit(lambda: None, 4)
        self.scheduler.RegisterWork(unit)
        dispatch(self.scheduler, self.worker, 1)
        self.assertEqual(unit.GetWorkState(), Work_State.Failed)
        self.assertIsInstance(unit.GetWorkFailure(), TypeError)


if __name__ == "__main__":
    unittest.main()
