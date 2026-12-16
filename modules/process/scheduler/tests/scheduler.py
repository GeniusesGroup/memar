# For license and copyright information please see the LEGAL file in the code repository
"""Unit expectations for Process Scheduler, described in scheduler.md."""
import sys
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Event

BUDGET_SECONDS = 10
TOP = next(path for path in Path(__file__).resolve().parents if (path / "modules").is_dir())
sys.path.insert(0, str(TOP))

from modules.process.scheduler.scheduler import (
    Execution_Completed, Execution_Failed, Execution_Indeterminate,
    Execution_Ready, Execution_Waiting, Generator_Work_Unit,
    Generator_Worker, Scheduler,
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
        self.scheduler = Scheduler()
        self.addCleanup(self.scheduler.Close)
        self.clock = Clock()
        self.worker = Generator_Worker(self.clock)

    def submit(self, factory, weight=4):
        execution, error = self.scheduler.SubmitWork(Generator_Work_Unit(factory), weight)
        self.assertIsNone(error)
        return execution

    def run_next(self, worker=None, slice=1):
        return self.scheduler.RunNextCooperatively(worker or self.worker, slice)

    def test_expiry_preserves_progress_and_requeues_in_weight_order(self):
        seen = []

        def work(name):
            for index in range(2):
                seen.append((name, index))
                self.clock.advance(1)
                yield
            return name

        low = self.submit(lambda: work("low"), 1)
        high = self.submit(lambda: work("high"), 5)
        self.assertEqual(self.run_next(), (True, None))
        self.assertEqual(high.GetExecutionState(), Execution_Ready)
        self.assertEqual(self.run_next(), (True, None))
        self.assertEqual(self.run_next(), (True, None))
        self.assertEqual(high.GetExecutionState(), Execution_Completed)
        self.assertEqual(seen[:2], [("high", 0), ("high", 1)])
        while self.run_next()[0]:
            pass
        self.assertEqual(low.GetExecutionState(), Execution_Completed)

    def test_duplicate_submissions_have_independent_continuations(self):
        seen = []

        def work():
            for value in range(2):
                seen.append(value)
                self.clock.advance(1)
                yield

        unit = Generator_Work_Unit(work)
        first, error = self.scheduler.SubmitWork(unit, 4)
        self.assertIsNone(error)
        second, error = self.scheduler.SubmitWork(unit, 4)
        self.assertIsNone(error)
        self.assertIsNot(first, second)
        while self.run_next()[0]:
            pass
        self.assertEqual(seen.count(0), 2)
        self.assertEqual(seen.count(1), 2)
        self.assertEqual(first.GetExecutionState(), Execution_Completed)
        self.assertEqual(second.GetExecutionState(), Execution_Completed)

    def test_reused_generator_is_rejected_at_submission(self):
        def work():
            yield

        shared = work()
        unit = Generator_Work_Unit(lambda: shared)
        first, error = self.scheduler.SubmitWork(unit, 4)
        self.assertIsNone(error)
        second, error = self.scheduler.SubmitWork(unit, 4)
        self.assertIsNone(second)
        self.assertIsNotNone(error)
        self.assertEqual(first.GetExecutionState(), Execution_Ready)

    def test_wait_signal_before_registration_and_while_idle(self):
        for early in (True, False):
            signal = Signal()
            if early:
                signal.ready.set()

            def work():
                yield signal
                return "done"

            execution = self.submit(work)
            self.assertEqual(self.run_next(), (True, None))
            if not early:
                self.assertEqual(execution.GetExecutionState(), Execution_Waiting)
                signal.ready.set()
            limit = time.monotonic() + 2
            while execution.GetExecutionState() == Execution_Waiting and time.monotonic() < limit:
                time.sleep(0.005)
            self.assertEqual(execution.GetExecutionState(), Execution_Ready)
            self.assertEqual(self.run_next(), (True, None))
            self.assertEqual(execution.GetExecutionState(), Execution_Completed)

    def test_concurrent_reconsider_and_claim_do_not_duplicate_execution(self):
        signal = Signal()
        entered, release = Event(), Event()
        seen = []

        def work():
            yield signal
            seen.append("run")
            entered.set()
            release.wait(timeout=2)
            yield

        execution = self.submit(work)
        self.assertEqual(self.run_next(), (True, None))
        signal.ready.set()
        try:
            with ThreadPoolExecutor(max_workers=4) as pool:
                list(pool.map(lambda _: self.scheduler.ReconsiderExecution(execution), range(8)))
                first = pool.submit(self.run_next)
                self.assertTrue(entered.wait(timeout=2))
                second = pool.submit(self.run_next)
                self.assertEqual(second.result(timeout=2), (False, None))
                release.set()
                self.assertEqual(first.result(timeout=2), (True, None))
        finally:
            release.set()
        while self.run_next()[0]:
            pass
        self.assertEqual(seen, ["run"])

    def test_work_failure_is_terminal_and_observable(self):
        failure = ValueError("work failed")

        def work():
            yield
            raise failure

        execution = self.submit(work)
        self.assertEqual(self.run_next(), (True, None))
        self.assertEqual(execution.GetExecutionState(), Execution_Failed)
        self.assertIs(execution.GetExecutionFailure(), failure)
        self.assertEqual(self.run_next(), (False, None))

    def test_worker_failure_does_not_requeue_uncertain_work(self):
        class BrokenWorker:
            def CanExecute(self, execution):
                return True

            def RunSlice(self, assignment, slice):
                raise RuntimeError("worker lost")

        def work():
            yield

        execution = self.submit(work)
        ran, error = self.run_next(BrokenWorker())
        self.assertFalse(ran)
        self.assertIsInstance(error, RuntimeError)
        self.assertEqual(execution.GetExecutionState(), Execution_Indeterminate)
        self.assertEqual(self.run_next(), (False, None))

    def test_cooperative_worker_cannot_claim_preemptive_guarantee(self):
        ran, error = self.scheduler.RunNext(self.worker, 1)
        self.assertFalse(ran)
        self.assertIsNotNone(error)


if __name__ == "__main__":
    unittest.main()
