# For license and copyright information please see the LEGAL file in the code repository
"""State assignment and registration-scoped wake behavior."""
import unittest

from modules.process.scheduler.scheduler import Cooperative_Worker, Work_State, Work_Unit
from modules.process.scheduler.tests.support import Manual_Scheduler

BUDGET_SECONDS = 10


class WaitingWork(Work_Unit):
    def __init__(self, early=False, flight=False):
        super().__init__(3)
        self.assigners = []
        self.early, self.flight = early, flight

    def _resume(self):
        if self.assigners:
            return Work_State.Completed
        self.assigners.append(self._assigner)
        if self.early:
            self._assigner.Assign__Work_State(Work_State.Ready)
        return Work_State.InFlight if self.flight else Work_State.Waiting


class StateAssignment(unittest.TestCase):
    def setUp(self):
        self.scheduler = Manual_Scheduler()
        self.worker = Cooperative_Worker("worker")
        self.scheduler.RegisterWorker(self.worker)

    def test_early_notification_is_latched(self):
        work = WaitingWork(early=True)
        self.scheduler.RegisterWork(work)
        self.scheduler._dispatch(self.worker)
        self.assertEqual(work.GetWorkState(), Work_State.Ready)
        self.scheduler._dispatch(self.worker)
        self.assertEqual(work.GetWorkState(), Work_State.Completed)

    def test_stale_and_duplicate_notifications_cannot_change_later_dispatch(self):
        work = WaitingWork()
        self.scheduler.RegisterWork(work)
        self.scheduler._dispatch(self.worker)
        self.assertEqual(work.GetWorkState(), Work_State.Waiting)
        assigner = work.assigners[0]
        assigner.Assign__Work_State(Work_State.Ready)
        self.assertEqual(work.GetWorkState(), Work_State.Ready)
        with self.assertRaises(ValueError):
            assigner.Assign__Work_State(Work_State.Ready)
        self.scheduler._dispatch(self.worker)
        self.assertEqual(work.GetWorkState(), Work_State.Completed)

    def test_unregister_invalidates_assignment_and_reregistration_rechecks(self):
        work = WaitingWork()
        identity = self.scheduler.RegisterWork(work)
        self.scheduler._dispatch(self.worker)
        assigner = work.assigners[0]
        self.scheduler.UnregisterWork(identity)
        with self.assertRaises(ValueError):
            assigner.Assign__Work_State(Work_State.Ready)
        self.scheduler.RegisterWork(work)
        self.assertEqual(work.GetWorkState(), Work_State.Ready)

    def test_assigner_cannot_assert_arbitrary_state(self):
        work = WaitingWork()
        self.scheduler.RegisterWork(work)
        self.scheduler._dispatch(self.worker)
        with self.assertRaises(ValueError):
            work.assigners[0].Assign__Work_State(Work_State.Completed)
        self.assertEqual(work.GetWorkState(), Work_State.Waiting)

    def test_inflight_retains_worker_until_worker_confirms_release(self):
        class DeviceWorker(Cooperative_Worker):
            def Dispatch(self, unit, assigner=None):
                self.release = assigner
                return super().Dispatch(unit, assigner)

        self.scheduler.UnregisterWorker("worker")
        worker = DeviceWorker("device")
        self.scheduler.RegisterWorker(worker)
        work = WaitingWork(early=True, flight=True)
        self.scheduler.RegisterWork(work)
        self.scheduler._dispatch(worker)
        self.assertEqual(work.GetWorkState(), Work_State.InFlight)
        with self.assertRaises(ValueError):
            self.scheduler.UnregisterWork(work.GetWorkUnitIdentifier())
        with self.assertRaises(ValueError):
            work.assigners[0].Assign__Work_State(Work_State.Ready)
        self.assertFalse(self.scheduler._dispatch(worker))
        worker.release.Assign__Work_State(Work_State.Ready)
        self.assertEqual(work.GetWorkState(), Work_State.Ready)
        self.assertTrue(self.scheduler._dispatch(worker))


if __name__ == "__main__":
    unittest.main()
