# For license and copyright information please see the LEGAL file in the code repository
"""Unit expectations for scheduler ownership and direct query responses."""
BUDGET_SECONDS = 15
import unittest
from threading import Event

from modules.process.scheduler.tests.support import Signal
from modules.process.scheduler.scheduler import Cooperative_Worker, Generator_Work_Unit, Scheduler, Work_Unit_State
from modules.process.scheduler.services.observations import Get_Work_Unit, Get_Work_Unit_Request

BUDGET_SECONDS = 15


class Manual_Scheduler(Scheduler):
    def _notify(self, record=None):
        pass



class Ownership(unittest.TestCase):
    def setUp(self):
        self.scheduler = Manual_Scheduler()
        self.worker = Cooperative_Worker("worker")
        self.scheduler.RegisterWorker(self.worker)

    def test_only_scheduler_can_enter_work(self):
        work = Generator_Work_Unit(lambda: iter(()), 3)
        with self.assertRaises(ValueError):
            self.worker.Dispatch(work)
        with self.assertRaises(ValueError):
            work.Execute(self.worker)

    def test_waiting_work_is_cancelled_through_its_state(self):
        signal = Signal()
        def run():
            yield signal
            return 7
        work = Generator_Work_Unit(run, 3)
        self.scheduler.RegisterWork(work)
        self.scheduler._dispatch(self.worker)
        self.assertEqual(work.GetWorkUnitState(), Work_Unit_State.Waiting)
        work.Assign__Work_Unit_State(Work_Unit_State.Cancelled)
        signal.event.set()
        self.assertEqual(work.GetWorkUnitState(), Work_Unit_State.Cancelled)
        for name in ("UnregisterWork", "UnregisterWorker", "RequestCancellation", "GetWorkUnit", "GetWorker",
                     "ListWorkUnitsByState", "ListWorkersByState"):
            self.assertFalse(hasattr(self.scheduler, name))

    def test_query_response_exposes_subject_directly(self):
        work = Generator_Work_Unit(lambda: iter(()), 3)
        identity = work.GetWorkUnitIdentifier()
        self.scheduler.RegisterWork(work)
        response, error = Get_Work_Unit(self.scheduler, lambda *_: True).Invoke(Get_Work_Unit_Request(identity))
        self.assertIsNone(error)
        self.assertEqual(response.GetWorkUnitIdentifier(), identity)
        self.assertEqual(response.GetWorkUnitState(), Work_Unit_State.Ready)
        self.assertEqual(response.GetWeight(), 3)
        self.assertFalse(hasattr(response, "GetWorkSnapshot"))
