# For license and copyright information please see the LEGAL file in the code repository
"""Service binding preserves distinct calls, ingress context and nested scheduling."""
import sys
import unittest
from pathlib import Path

BUDGET_SECONDS = 10
TOP = next(path for path in Path(__file__).resolve().parents if (path / "modules").is_dir())
sys.path.insert(0, str(TOP))

from modules.process.service.invocation import (
    current_weight, management_invocation, service_invocation, service_scheduler, use_scheduler,
)
from modules.net.srpc.incoming import invoke_incoming
from modules.process.scheduler.scheduler import Work_Unit_State
from modules.process.scheduler.services.observations import (
    List_Work_Units_By_State, List_Work_Units_By_State_Request,
)


def running_ids(scheduler):
    service = List_Work_Units_By_State(scheduler, lambda *_: True)
    response, error = service.Invoke(List_Work_Units_By_State_Request(Work_Unit_State.Running, 256))
    if error is not None:
        raise error
    return response.GetWorkUnitIdentifiers()


class Service:
    def GetWeight(self):
        return 7

    @service_invocation
    def Invoke(self, request):
        return request()

    def HandleIncoming(self, socket, request):
        return socket, self.Invoke(request)


class BindingTests(unittest.TestCase):
    def test_keyword_only_service_calls_remain_supported(self):
        class KeywordService(Service):
            @service_invocation
            def Invoke(self, *, value):
                return value

        self.assertEqual(KeywordService().Invoke(value=17), 17)

    def test_incoming_retains_socket_and_delegates_once(self):
        service = Service()
        socket = object()
        seen = []

        def request():
            scheduler = service_scheduler()
            page = running_ids(scheduler)
            seen.append((page, current_weight()))
            return 42

        self.assertEqual(invoke_incoming(service, socket, request), (socket, 42))
        self.assertEqual(len(seen[0][0]), 1)
        self.assertEqual(seen[0][1], 7)

    def test_incoming_call_retains_transport_identity(self):
        def request():
            return running_ids(service_scheduler())

        _, identities = invoke_incoming(Service(), None, request, call_identifier="call-1")
        self.assertEqual(identities, ("call-1",))

    def test_incoming_management_uses_its_own_driver(self):
        class Management(Service):
            @management_invocation
            def Invoke(self, request):
                return request()

        def refuse(weight, operation):
            raise AssertionError("Management must retain independent admission")

        with use_scheduler(refuse):
            self.assertEqual(invoke_incoming(Management(), None, lambda: 42), (None, 42))

    def test_nested_same_service_and_request_are_distinct(self):
        service = Service()
        counts = []

        def request():
            page = running_ids(service_scheduler())
            counts.append(len(page))
            if len(counts) == 1:
                return service.Invoke(request)
            return "done"

        self.assertEqual(invoke_incoming(service, object(), request)[1], "done")
        self.assertEqual(counts, [1, 2])


if __name__ == "__main__":
    unittest.main()
