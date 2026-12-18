# For license and copyright information please see the LEGAL file in the code repository
"""State assignment and registration-scoped wake behavior."""
import unittest

from modules.process.scheduler.scheduler import Cooperative_Worker, Work_Unit_State, Work_Unit
from modules.process.scheduler.tests.support import Manual_Scheduler

BUDGET_SECONDS = 10


class WaitingWork(Work_Unit):
    def __init__(self, early=False, flight=False):
        super().__init__(3)
        self.assigners = []
        self.early, self.flight = early, flight

    def _resume(self):
        if self.assigners:
            return Work_Unit_State.Completed
        self.assigners.append(self)
        if self.early:
            self.Assign__Work_Unit_State(Work_Unit_State.Ready)
        return Work_Unit_State.InFlight if self.flight else Work_Unit_State.Waiting


class StateAssignment(unittest.TestCase):
    def setUp(self):
        self.scheduler = Manual_Scheduler()
        self.worker = Cooperative_Worker("worker")
        self.scheduler.RegisterWorker(self.worker)

    def test_early_notification_is_latched(self):
        work = WaitingWork(early=True)
        self.scheduler.RegisterWork(work)
        self.scheduler._dispatch(self.worker)
        self.assertEqual(work.GetWorkUnitState(), Work_Unit_State.Ready)
        self.scheduler._dispatch(self.worker)
        self.assertEqual(work.GetWorkUnitState(), Work_Unit_State.Completed)

    def test_stale_and_duplicate_notifications_cannot_change_later_dispatch(self):
        work = WaitingWork()
        self.scheduler.RegisterWork(work)
        self.scheduler._dispatch(self.worker)
        self.assertEqual(work.GetWorkUnitState(), Work_Unit_State.Waiting)
        assigner = work.assigners[0]
        assigner.Assign__Work_Unit_State(Work_Unit_State.Ready)
        self.assertEqual(work.GetWorkUnitState(), Work_Unit_State.Ready)
        with self.assertRaises(ValueError):
            assigner.Assign__Work_Unit_State(Work_Unit_State.Ready)
        self.scheduler._dispatch(self.worker)
        self.assertEqual(work.GetWorkUnitState(), Work_Unit_State.Completed)

    def test_waiting_work_cancels_without_unregistration(self):
        work = WaitingWork()
        self.scheduler.RegisterWork(work)
        self.scheduler._dispatch(self.worker)
        work.Assign__Work_Unit_State(Work_Unit_State.Cancelled)
        self.assertEqual(work.GetWorkUnitState(), Work_Unit_State.Cancelled)
        with self.assertRaises(ValueError):
            self.scheduler.RegisterWork(work)

    def test_assigner_cannot_assert_arbitrary_state(self):
        work = WaitingWork()
        self.scheduler.RegisterWork(work)
        self.scheduler._dispatch(self.worker)
        with self.assertRaises(ValueError):
            work.assigners[0].Assign__Work_Unit_State(Work_Unit_State.Completed)
        self.assertEqual(work.GetWorkUnitState(), Work_Unit_State.Waiting)

    def test_inflight_retains_worker_until_worker_confirms_release(self):
        class DeviceWorker(Cooperative_Worker):
            def Dispatch(self, unit):
                return super().Dispatch(unit)

        worker = DeviceWorker("device")
        self.scheduler.RegisterWorker(worker)
        work = WaitingWork(flight=True)
        self.scheduler.RegisterWork(work)
        self.scheduler._dispatch(worker)
        self.assertEqual(work.GetWorkUnitState(), Work_Unit_State.InFlight)
        with self.assertRaises(ValueError):
            work.Assign__Work_Unit_State(Work_Unit_State.Cancelled)
        self.assertFalse(self.scheduler._dispatch(worker))
        worker._set_state("Idle")
        self.scheduler.UpdateWorker(worker)
        work.Assign__Work_Unit_State(Work_Unit_State.Ready)
        self.assertEqual(work.GetWorkUnitState(), Work_Unit_State.Ready)
        self.assertTrue(self.scheduler._dispatch(worker))


if __name__ == "__main__":
    unittest.main()
