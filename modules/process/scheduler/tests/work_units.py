# For license and copyright information please see the LEGAL file in the code repository
"""Unit expectations for resumable work, resource ownership and observation."""
import sys
import unittest
from pathlib import Path
from threading import Event, Thread

BUDGET_SECONDS = 10
TOP = next(path for path in Path(__file__).resolve().parents if (path / "modules").is_dir())
sys.path.insert(0, str(TOP))

from modules.process.scheduler.tests.support import Manual_Scheduler, register, dispatch, refresh

from modules.process.scheduler.scheduler import (
    Scheduler, Work_Unit, Generator_Work_Unit, Cooperative_Worker,
    Scheduling_Policy, Work_State, Work_Unit_Wait,
)


class Signal:
    def __init__(self):
        self.event = Event()

    def IsReady(self):
        return self.event.is_set()


class WorkTests(unittest.TestCase):
    def setUp(self):
        self.scheduler = Manual_Scheduler()
        self.cpu = Cooperative_Worker("cpu-0")
        self.other = Cooperative_Worker("gpu-0")
        for worker in (self.cpu, self.other):
            self.scheduler.RegisterWorker(worker)

    def test_registration_is_single_owner_and_submission_is_single_use(self):
        unit = Generator_Work_Unit(lambda: iter([None]), 5)
        self.scheduler.RegisterWork(unit)
        self.assertEqual(unit.GetWorkState(), Work_State.Ready)
        with self.assertRaises(ValueError):
            self.scheduler.RegisterWork(unit)
        with self.assertRaises(ValueError):
            Manual_Scheduler().RegisterWork(unit)
        self.assertTrue(dispatch(self.scheduler, self.cpu, 1))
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
        self.scheduler.RegisterWork(unit)
        dispatch(self.scheduler, self.cpu, 1)
        self.assertEqual(unit.GetWorkState(), Work_State.Waiting)
        refresh(self.scheduler, unit.GetWorkUnitIdentifier())
        refresh(self.scheduler, unit.GetWorkUnitIdentifier())
        dispatch(self.scheduler, self.other, 1)
        self.assertEqual(seen, [1, 2])
        self.assertEqual(unit.GetResult(), 42)
        self.assertFalse(dispatch(self.scheduler, self.cpu, 1))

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
        register(self.scheduler, first, Scheduling_Policy(key="sender", ordered=True))
        register(self.scheduler, second, Scheduling_Policy(key="sender", ordered=True))
        register(self.scheduler, third, Scheduling_Policy(key="other", worker_id="gpu-0"))
        dispatch(self.scheduler, self.cpu, 1)
        self.assertFalse(dispatch(self.scheduler, self.cpu, 1))
        dispatch(self.scheduler, self.other, 1)
        self.assertEqual(seen, ["first", "third"])
        signal.event.set()
        refresh(self.scheduler, first.GetWorkUnitIdentifier())
        dispatch(self.scheduler, self.cpu, 1)
        dispatch(self.scheduler, self.cpu, 1)
        self.assertEqual(seen, ["first", "third", "second"])

    def test_live_key_cannot_be_removed_or_interrupted(self):
        entered, release = Event(), Event()

        def work():
            entered.set()
            release.wait(2)
            yield
            return "finished"

        first = Generator_Work_Unit(work, 5)
        second = Generator_Work_Unit(lambda: iter([]), 4)
        policy = Scheduling_Policy(key="sender")
        register(self.scheduler, first, policy)
        register(self.scheduler, second, policy)
        thread = Thread(target=lambda: dispatch(self.scheduler, self.cpu, 1))
        thread.start()
        try:
            self.assertTrue(entered.wait(2))
            with self.assertRaises(ValueError):
                self.scheduler.UnregisterWork(first.GetWorkUnitIdentifier())
            self.scheduler.Close()
            self.assertFalse(dispatch(self.scheduler, self.other, 1))
        finally:
            release.set()
            thread.join(2)
        self.assertEqual(first.GetWorkState(), Work_State.Completed)
        self.assertEqual(first.GetResult(), "finished")
        self.assertTrue(dispatch(self.scheduler, self.other, 1))

    def test_in_flight_keeps_resource_until_confirmed(self):
        signal = Signal()

        class DeviceWork(Work_Unit):
            def __init__(self):
                super().__init__(5)
                self.started = False

            def _resume(self):
                if not self.started:
                    self.started = True
                    self._wait = signal
                    return Work_State.InFlight
                return Work_State.Completed

        unit = DeviceWork()
        register(self.scheduler, unit, Scheduling_Policy(key="device"))
        dispatch(self.scheduler, self.other, 1)
        self.assertEqual(unit.GetWorkState(), Work_State.InFlight)
        with self.assertRaises(ValueError):
            self.scheduler.UnregisterWork(unit.GetWorkUnitIdentifier())
        other = Generator_Work_Unit(lambda: iter([]), 4)
        register(self.scheduler, other, Scheduling_Policy(key="device"))
        self.assertFalse(dispatch(self.scheduler, self.cpu, 1))
        signal.event.set()
        refresh(self.scheduler, unit.GetWorkUnitIdentifier())
        self.assertEqual(unit.GetWorkState(), Work_State.Ready)
        dispatch(self.scheduler, self.other, 1)
        self.assertEqual(unit.GetWorkState(), Work_State.Completed)
        self.assertTrue(dispatch(self.scheduler, self.cpu, 1))

    def test_observation_is_bounded_and_stale_cursors_are_rejected(self):
        units = [Generator_Work_Unit(lambda: iter([]), 4) for _ in range(3)]
        for unit in units:
            self.scheduler.RegisterWork(unit)
        page = self.scheduler._list_work_units_by_state(Work_State.Ready, 2)
        self.assertEqual(len(page.ids), 2)
        self.assertIsNotNone(page.cursor)
        dispatch(self.scheduler, self.cpu, 1)
        with self.assertRaises(ValueError):
            self.scheduler._list_work_units_by_state(Work_State.Ready, 2, page.cursor)
        self.assertEqual(self.scheduler._read_worker("cpu-0")[0], "cpu-0")
        self.assertEqual(len(self.scheduler._list_workers_by_state("Idle", 2).ids), 2)

    def test_failure_is_observable(self):
        def work():
            raise ValueError("failed")
            yield

        unit = Generator_Work_Unit(work, 4)
        self.scheduler.RegisterWork(unit)
        dispatch(self.scheduler, self.cpu, 1)
        self.assertEqual(unit.GetWorkState(), Work_State.Failed)
        self.assertIsInstance(unit.GetWorkFailure(), ValueError)

    def test_explicit_placement_rejects_unknown_or_unsupported_worker(self):
        class Unsupported(Cooperative_Worker):
            def _supports_work(self, unit):
                return False

        self.scheduler.RegisterWorker(Unsupported("unsupported"))
        for identity in ("missing", "unsupported"):
            unit = Generator_Work_Unit(lambda: iter([]), 4)
            with self.assertRaises(ValueError):
                register(self.scheduler, unit, Scheduling_Policy(worker_id=identity))

    def test_pinned_worker_cannot_be_removed_with_pending_work(self):
        unit = Generator_Work_Unit(lambda: iter([]), 4)
        register(self.scheduler, unit, Scheduling_Policy(worker_id="cpu-0"))
        with self.assertRaises(ValueError):
            self.scheduler.UnregisterWorker("cpu-0")
        dispatch(self.scheduler, self.cpu, 1)
        self.scheduler.UnregisterWorker("cpu-0")

    def test_weight_orders_eligible_work(self):
        first = Generator_Work_Unit(lambda: iter([]), 255)
        second = Generator_Work_Unit(lambda: iter([]), 1)
        self.scheduler.RegisterWork(first)
        self.scheduler.RegisterWork(second)
        dispatch(self.scheduler, self.cpu, 1)
        self.assertEqual(first.GetWorkState(), Work_State.Completed)
        self.assertEqual(second.GetWorkState(), Work_State.Ready)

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
        register(self.scheduler, first, policy)
        register(self.scheduler, second, policy)
        dispatch(self.scheduler, self.cpu, 1)
        dispatch(self.scheduler, self.cpu, 1)
        self.assertEqual(first.GetWorkState(), Work_State.Failed)
        self.assertIsInstance(first.GetWorkFailure(), ValueError)
        self.assertEqual(closed, [True])
        dispatch(self.scheduler, self.cpu, 1)
        self.assertEqual(second.GetWorkState(), Work_State.Completed)


if __name__ == "__main__":
    unittest.main()
