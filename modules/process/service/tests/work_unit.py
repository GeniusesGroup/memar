# For license and copyright information please see the LEGAL file in the code repository
"""Unit expectations for a separately bound service invocation."""
import unittest

from modules.process.scheduler.scheduler import Caller_Scheduler, Cooperative_Worker, Scheduling_Policy, Work_State
from modules.process.service.invocation import Service_Work_Unit, service_invocation

BUDGET_SECONDS = 15


class Service:
    def __init__(self):
        self.calls = 0

    def GetWeight(self):
        return 3

    @service_invocation
    def Invoke(self, request):
        self.calls += 1
        return request, None


class ServiceWorkUnit(unittest.TestCase):
    def test_binding_is_separate_and_response_is_available_after_execution(self):
        service = Service()
        self.assertFalse(hasattr(service, "GetWorkUnitIdentifier"))
        scheduler = Caller_Scheduler()
        worker = Cooperative_Worker()
        scheduler.RegisterWorker(worker)
        unit = Service_Work_Unit()
        policy = Scheduling_Policy(worker_id=worker.GetWorkerIdentifier())
        unit.Bind__Service(service, "request", policy)
        self.assertEqual(unit.Get__Response(), (None, False))
        scheduler.RegisterWork(unit)
        self.assertEqual(unit.GetWorkState(), Work_State.Completed)
        self.assertEqual(unit.Get__Response(), ("request", True))
        self.assertEqual(service.calls, 1)
        with self.assertRaises(ValueError):
            unit.Bind__Service(service, "another", policy)

    def test_unbound_and_failed_invocations_have_no_response(self):
        scheduler = Caller_Scheduler()
        worker = Cooperative_Worker()
        scheduler.RegisterWorker(worker)
        policy = Scheduling_Policy(worker_id=worker.GetWorkerIdentifier())
        unit = Service_Work_Unit()
        with self.assertRaises(ValueError):
            scheduler.RegisterWork(unit)

        class Failing(Service):
            @service_invocation
            def Invoke(self, request):
                return None, ValueError("refused")

        unit.Bind__Service(Failing(), "request", policy)
        scheduler.RegisterWork(unit)
        self.assertEqual(unit.GetWorkState(), Work_State.Failed)
        self.assertIsInstance(unit.GetWorkFailure(), ValueError)
        self.assertEqual(unit.Get__Response(), (None, False))

    def test_an_invocation_can_use_an_existing_subject_identity(self):
        service = Service()
        unit = Service_Work_Unit(identifier="request-node")
        unit.Bind__Service(service, "request", Scheduling_Policy(worker_id="worker"))
        self.assertEqual(unit.GetWorkUnitIdentifier(), "request-node")
        self.assertFalse(hasattr(unit, "GetAssociatedRequestIdentifier"))
