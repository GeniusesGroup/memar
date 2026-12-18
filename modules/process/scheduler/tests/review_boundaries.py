# For license and copyright information please see the LEGAL file in the code repository
"""Regression checks for worker authority and scheduler recovery."""
import unittest
from threading import Event

from modules.process.scheduler.scheduler import Cooperative_Worker, Generator_Work_Unit, Scheduler, Work_Unit_State, Work_Unit
from modules.process.scheduler.tests.support import Manual_Scheduler

BUDGET_SECONDS = 15


class ReviewBoundaries(unittest.TestCase):
    def setUp(self):
        self.scheduler = Manual_Scheduler()
        self.worker = Cooperative_Worker("worker")
        self.scheduler.RegisterWorker(self.worker)

    def test_worker_cannot_change_the_work_result(self):
        class MisreportingWorker(Cooperative_Worker):
            def Dispatch(self, unit):
                super().Dispatch(unit)
                return Work_Unit_State.Completed

        class WaitingWork(Work_Unit):
            def _resume(self):
                return Work_Unit_State.Waiting

        worker = MisreportingWorker("other")
        self.scheduler.RegisterWorker(worker)
        unit = WaitingWork(3)
        self.scheduler.RegisterWork(unit)
        with self.assertRaises(ValueError):
            self.scheduler._dispatch(worker)
        self.assertEqual(unit.GetWorkUnitState(), Work_Unit_State.Indeterminate)
        self.assertEqual(worker.GetWorkerState(), "Quarantined")
        self.assertFalse(hasattr(self.scheduler, "UnregisterWorker"))

    def test_unavailable_workers_are_retained_but_not_eligible(self):
        self.worker._set_state("Unavailable")
        self.scheduler.UpdateWorker(self.worker)
        other = Cooperative_Worker("unavailable")
        other._set_state("Unavailable")
        self.scheduler.RegisterWorker(other)
        with self.assertRaises(ValueError):
            self.scheduler.RegisterWork(Generator_Work_Unit(lambda: iter([]), 3))
        self.assertEqual(self.worker.GetWorkerState(), "Unavailable")

    def test_worker_state_is_rechecked_before_dispatch(self):
        unit = Generator_Work_Unit(lambda: iter([]), 3)
        self.scheduler.RegisterWork(unit)
        self.worker._set_state("Unavailable")
        self.scheduler.UpdateWorker(self.worker)
        self.assertFalse(self.scheduler._dispatch(self.worker))
        self.assertEqual(unit.GetWorkUnitState(), Work_Unit_State.Ready)

    def test_unclaimed_busy_worker_is_quarantined(self):
        unit = Generator_Work_Unit(lambda: iter([]), 3)
        self.scheduler.RegisterWork(unit)
        self.worker._set_state("Busy")
        self.scheduler.UpdateWorker(self.worker)
        self.assertEqual(self.worker.GetWorkerState(), "Quarantined")
        self.assertFalse(self.scheduler._dispatch(self.worker))

    def test_coordinator_recovers_after_transient_failure(self):
        class FlakyScheduler(Scheduler):
            def __init__(self):
                super().__init__()
                self.first = True

            def _refresh(self):
                if self.first:
                    self.first = False
                    raise RuntimeError("temporary coordinator failure")
                return super()._refresh()

        completed = Event()

        def work():
            completed.set()
            yield from ()

        scheduler = FlakyScheduler()
        scheduler.RegisterWorker(Cooperative_Worker())
        try:
            scheduler.RegisterWork(Generator_Work_Unit(work, 1))
            self.assertTrue(completed.wait(2))
        finally:
            scheduler.Close()

    def test_observation_reports_admitted_weight(self):
        from modules.process.scheduler.services.observations import Get_Work_Unit, Get_Work_Unit_Request
        unit = Generator_Work_Unit(lambda: iter([]), 3)
        identity = unit.GetWorkUnitIdentifier()
        self.scheduler.RegisterWork(unit)
        unit._weight = 9
        result, error = Get_Work_Unit(self.scheduler, lambda *_: True).Invoke(Get_Work_Unit_Request(identity))
        self.assertIsNone(error)
        self.assertEqual(result.GetWeight(), 3)


if __name__ == "__main__":
    unittest.main()
