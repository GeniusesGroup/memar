# For license and copyright information please see the LEGAL file in the code repository
"""Local service calls use generic work, without binding the Service itself."""
import unittest

from modules.process.scheduler.adapters.callable_work import Callable_Work_Unit
from modules.process.scheduler.scheduler import Caller_Scheduler, Cooperative_Worker, Work_Unit_State
from modules.process.service.invocation import invoke_service, service_invocation
from modules.net.srpc.incoming import invoke_incoming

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

    def HandleIncoming(self, socket, request):
        return self.Invoke(request)


class ServiceWorkUnit(unittest.TestCase):
    def test_local_and_incoming_calls_do_not_turn_service_into_work(self):
        service = Service()
        self.assertFalse(hasattr(service, "GetWorkUnitIdentifier"))
        self.assertEqual(invoke_service(service, "local"), ("local", None))
        self.assertEqual(invoke_incoming(service, object(), "remote"), ("remote", None))
        self.assertEqual(service.calls, 2)

    def test_callable_work_has_its_own_identity_and_result(self):
        scheduler = Caller_Scheduler()
        worker = Cooperative_Worker()
        scheduler.RegisterWorker(worker)
        unit = Callable_Work_Unit(lambda: 42, 3, identifier="request-node")
        self.assertEqual(unit.GetWorkUnitIdentifier(), "request-node")
        scheduler._register_on_caller(unit, worker)
        self.assertEqual(unit.GetWorkUnitState(), Work_Unit_State.Completed)
        self.assertEqual(unit.GetResult(), 42)

    def test_failed_callable_exposes_failure_in_state(self):
        scheduler = Caller_Scheduler()
        worker = Cooperative_Worker()
        scheduler.RegisterWorker(worker)

        def fail():
            raise ValueError("refused")

        unit = Callable_Work_Unit(fail, 3)
        scheduler._register_on_caller(unit, worker)
        state = unit.GetWorkUnitState()
        self.assertEqual(state, Work_Unit_State.Failed)
        self.assertEqual(str(unit._local_failure()), "refused")


if __name__ == "__main__":
    unittest.main()
