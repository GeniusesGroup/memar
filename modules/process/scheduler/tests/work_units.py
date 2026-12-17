# For license and copyright information please see the LEGAL file in the code repository
"""Unit expectations for resumable work, resource ownership and observation."""
import sys
import unittest
from pathlib import Path
from threading import Event, Thread

BUDGET_SECONDS = 10
TOP = next(path for path in Path(__file__).resolve().parents if (path / "modules").is_dir())
sys.path.insert(0, str(TOP))

from modules.process.scheduler.scheduler import (
    Scheduler, Work_Unit, Generator_Work_Unit, Cooperative_Worker,
    Scheduling_Policy, Work_State, In_Flight, Work_Unit_Wait,
)


class Signal:
    def __init__(self):
        self.event = Event()

    def IsReady(self):
        return self.event.is_set()


class WorkTests(unittest.TestCase):
    def setUp(self):
        self.scheduler = Scheduler()
        self.cpu = Cooperative_Worker("cpu-0")
        self.other = Cooperative_Worker("gpu-0")
        for worker in (self.cpu, self.other):
            self.scheduler.RegisterWorker(worker)

    def test_registration_is_single_owner_and_submission_is_single_use(self):
        unit = Generator_Work_Unit(lambda: iter([None]), 5)
        self.scheduler.RegisterWork(unit)
        self.assertEqual(self.scheduler.GetWorkUnit(unit.GetWorkUnitID()).state, Work_State.Registered)
        self.scheduler.SubmitWork(unit)
        with self.assertRaises(ValueError):
            self.scheduler.SubmitWork(unit)
        with self.assertRaises(ValueError):
            Scheduler().SubmitWork(unit)
        self.assertTrue(self.scheduler.RunNext(self.cpu, 1))
        self.assertEqual(unit.GetWorkState(), Work_State.Completed)

    def test_wait_is_latched_and_resumes_once(self):
        signal = Signal()
        signal.event.set()
        seen = []

        def work():
            seen.append(1)
            yield signal
            seen.append(2)
            return 42

        unit = Generator_Work_Unit(work, 4)
        self.scheduler.SubmitWork(unit)
        self.scheduler.RunNext(self.cpu, 1)
        self.assertEqual(unit.GetWorkState(), Work_State.Waiting)
        self.scheduler.ReconsiderWork(unit.GetWorkUnitID())
        self.scheduler.ReconsiderWork(unit.GetWorkUnitID())
        self.scheduler.RunNext(self.other, 1)
        self.assertEqual(seen, [1, 2])
        self.assertEqual(unit.GetResult(), 42)
        self.assertFalse(self.scheduler.RunNext(self.cpu, 1))

    def test_key_exclusion_and_optional_order_across_waits(self):
        signal = Signal()
        seen = []

        def work(name, wait=False):
            seen.append(name)
            if wait:
                yield signal
            return name

        first = Generator_Work_Unit(lambda: work("first", True), 4)
        second = Generator_Work_Unit(lambda: work("second"), 4)
        third = Generator_Work_Unit(lambda: work("third"), 4)
        self.scheduler.SubmitWithPolicy(first, Scheduling_Policy(key="sender", ordered=True))
        self.scheduler.SubmitWithPolicy(second, Scheduling_Policy(key="sender", ordered=True))
        self.scheduler.SubmitWithPolicy(third, Scheduling_Policy(key="other", worker_id="gpu-0"))
        self.scheduler.RunNext(self.cpu, 1)
        self.assertFalse(self.scheduler.RunNext(self.cpu, 1))
        self.scheduler.RunNext(self.other, 1)
        self.assertEqual(seen, ["first", "third"])
        signal.event.set()
        self.scheduler.ReconsiderWork(first.GetWorkUnitID())
        self.scheduler.RunNext(self.cpu, 1)
        self.scheduler.RunNext(self.cpu, 1)
        self.assertEqual(seen, ["first", "third", "second"])

    def test_live_key_excludes_other_workers_and_cancellation_does_not_release_it(self):
        entered, release = Event(), Event()

        def work():
            entered.set()
            release.wait(2)
            yield

        first = Generator_Work_Unit(work, 5)
        second = Generator_Work_Unit(lambda: iter([]), 4)
        policy = Scheduling_Policy(key="sender")
        self.scheduler.SubmitWithPolicy(first, policy)
        self.scheduler.SubmitWithPolicy(second, policy)
        thread = Thread(target=lambda: self.scheduler.RunNext(self.cpu, 1))
        thread.start()
        try:
            self.assertTrue(entered.wait(2))
            self.scheduler.RequestCancellation(first.GetWorkUnitID())
            self.assertFalse(self.scheduler.RunNext(self.other, 1))
        finally:
            release.set()
            thread.join(2)
        self.assertEqual(first.GetWorkState(), Work_State.Cancelled)
        self.assertTrue(self.scheduler.RunNext(self.other, 1))

    def test_in_flight_keeps_resource_until_confirmed(self):
        signal = Signal()

        class DeviceWork(Work_Unit):
            def _resume(self, assignment, worker_id):
                return In_Flight(signal)

        unit = DeviceWork(5)
        self.scheduler.SubmitWithPolicy(unit, Scheduling_Policy(key="device"))
        self.scheduler.RunNext(self.other, 1)
        self.assertEqual(unit.GetWorkState(), Work_State.InFlight)
        self.scheduler.RequestCancellation(unit.GetWorkUnitID())
        other = Generator_Work_Unit(lambda: iter([]), 4)
        self.scheduler.SubmitWithPolicy(other, Scheduling_Policy(key="device"))
        self.assertFalse(self.scheduler.RunNext(self.cpu, 1))
        signal.event.set()
        self.scheduler.ReconsiderWork(unit.GetWorkUnitID())
        self.assertEqual(unit.GetWorkState(), Work_State.Ready)
        self.scheduler.RunNext(self.other, 1)
        self.assertEqual(unit.GetWorkState(), Work_State.Cancelled)
        self.assertTrue(self.scheduler.RunNext(self.cpu, 1))

    def test_observation_is_bounded_and_stale_cursors_are_rejected(self):
        units = [Generator_Work_Unit(lambda: iter([]), 4) for _ in range(3)]
        for unit in units:
            self.scheduler.SubmitWork(unit)
        page = self.scheduler.ListWorkUnitsByState(Work_State.Ready, 2)
        self.assertEqual(len(page.ids), 2)
        self.assertIsNotNone(page.cursor)
        self.scheduler.RunNext(self.cpu, 1)
        with self.assertRaises(ValueError):
            self.scheduler.ListWorkUnitsByState(Work_State.Ready, 2, page.cursor)
        self.assertEqual(self.scheduler.GetWorker("cpu-0").id, "cpu-0")
        self.assertEqual(len(self.scheduler.ListWorkersByState("Idle", 2).ids), 2)

    def test_failure_is_observable(self):
        def work():
            raise ValueError("failed")
            yield

        unit = Generator_Work_Unit(work, 4)
        self.scheduler.SubmitWork(unit)
        self.scheduler.RunNext(self.cpu, 1)
        self.assertEqual(unit.GetWorkState(), Work_State.Failed)
        self.assertIsInstance(unit.GetWorkFailure(), ValueError)

    def test_explicit_placement_rejects_unknown_or_unsupported_worker(self):
        class Unsupported(Cooperative_Worker):
            def CanRun(self, unit):
                return False

        self.scheduler.RegisterWorker(Unsupported("unsupported"))
        for identity in ("missing", "unsupported"):
            unit = Generator_Work_Unit(lambda: iter([]), 4)
            with self.assertRaises(ValueError):
                self.scheduler.SubmitWithPolicy(unit, Scheduling_Policy(worker_id=identity))

    def test_pinned_worker_cannot_be_removed_with_pending_work(self):
        unit = Generator_Work_Unit(lambda: iter([]), 4)
        self.scheduler.SubmitWithPolicy(unit, Scheduling_Policy(worker_id="cpu-0"))
        with self.assertRaises(ValueError):
            self.scheduler.UnregisterWorker("cpu-0")
        self.scheduler.RunNext(self.cpu, 1)
        self.scheduler.UnregisterWorker("cpu-0")

    def test_selection_policy_can_choose_without_overriding_exclusion(self):
        scheduler = Scheduler(selection=lambda candidates, worker: candidates[-1].id)
        scheduler.RegisterWorker(self.cpu)
        first = Generator_Work_Unit(lambda: iter([]), 255)
        second = Generator_Work_Unit(lambda: iter([]), 1)
        scheduler.SubmitWork(first)
        scheduler.SubmitWork(second)
        scheduler.RunNext(self.cpu, 1)
        self.assertEqual(second.GetWorkState(), Work_State.Completed)
        self.assertEqual(first.GetWorkState(), Work_State.Ready)

    def test_ordered_key_dependency_cycle_fails_and_closes_continuation(self):
        closed = []
        second = Generator_Work_Unit(lambda: iter([]), 4)

        def first_work():
            try:
                yield Work_Unit_Wait(second)
            finally:
                closed.append(True)

        first = Generator_Work_Unit(first_work, 5)
        policy = Scheduling_Policy(key="sender", ordered=True)
        self.scheduler.SubmitWithPolicy(first, policy)
        self.scheduler.SubmitWithPolicy(second, policy)
        self.scheduler.RunNext(self.cpu, 1)
        self.scheduler.RunNext(self.cpu, 1)
        self.assertEqual(first.GetWorkState(), Work_State.Failed)
        self.assertIsInstance(first.GetWorkFailure(), ValueError)
        self.assertEqual(closed, [True])
        self.scheduler.RunNext(self.cpu, 1)
        self.assertEqual(second.GetWorkState(), Work_State.Completed)


if __name__ == "__main__":
    unittest.main()
