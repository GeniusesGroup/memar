# For license and copyright information please see the LEGAL file in the code repository
"""Scheduler observation services and their independent management capacity."""
import sys
import unittest
from importlib import import_module
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

BUDGET_SECONDS = 10
TOP = next(path for path in Path(__file__).resolve().parents if (path / "modules").is_dir())
sys.path.insert(0, str(TOP))

from modules.process.scheduler.tests.support import Manual_Scheduler, register, dispatch, refresh

from modules.process.scheduler.scheduler import Scheduler, Generator_Work_Unit, Work_Unit_State

observations = import_module("modules.process.scheduler.services.observations")


class ObservationTests(unittest.TestCase):
    def setUp(self):
        self.scheduler = Manual_Scheduler()
        from modules.process.scheduler.scheduler import Cooperative_Worker
        self.scheduler.RegisterWorker(Cooperative_Worker("gpu"))
        self.unit = Generator_Work_Unit(lambda: iter([]), 4)
        self.scheduler.RegisterWork(self.unit)

    def test_exact_lookup_and_state_page(self):
        get = observations.Get_Work_Unit(self.scheduler, lambda action, request: True)
        response, error = get.Invoke(observations.Get_Work_Unit_Request(self.unit.GetWorkUnitIdentifier()))
        self.assertIsNone(error)
        self.assertEqual(response.GetWorkUnitState(), Work_Unit_State.Ready)
        self.assertIsNone(response.Get__Worker_Identifier())
        listing = observations.List_Work_Units_By_State(self.scheduler, lambda action, request: True)
        page, error = listing.Invoke(observations.List_Work_Units_By_State_Request(Work_Unit_State.Ready, 1))
        self.assertIsNone(error)
        self.assertEqual(page.GetWorkUnitIdentifiers(), (self.unit.GetWorkUnitIdentifier(),))
        self.assertEqual(response.GetWorkUnitIdentifier(), self.unit.GetWorkUnitIdentifier())

    def test_work_unit_response_exposes_worker_identifier(self):
        pinned = Generator_Work_Unit(
            lambda: iter([]), 4, identifier="pinned", worker_identifier="gpu")
        self.scheduler.RegisterWork(pinned)
        response, error = observations.Get_Work_Unit(
            self.scheduler, lambda action, request: True
        ).Invoke(observations.Get_Work_Unit_Request("pinned"))
        self.assertIsNone(error)
        self.assertEqual(response.Get__Worker_Identifier(), "gpu")

    def test_each_query_is_authorized(self):
        seen = []

        def deny(action, request):
            seen.append(action)
            return False

        service = observations.Get_Work_Unit(self.scheduler, deny)
        response, error = service.Invoke(observations.Get_Work_Unit_Request(self.unit.GetWorkUnitIdentifier()))
        self.assertIsNone(response)
        self.assertIsInstance(error, PermissionError)
        self.assertEqual(seen, ["get-work-unit"])

    def test_worker_queries(self):
        from modules.process.scheduler.scheduler import Cooperative_Worker
        service = observations.Get_Worker(self.scheduler, lambda action, request: True)
        response, error = service.Invoke(observations.Get_Worker_Request("gpu"))
        self.assertIsNone(error)
        self.assertEqual(response.GetWorkerIdentifier(), "gpu")
        listing = observations.List_Workers_By_State(self.scheduler, lambda action, request: True)
        page, error = listing.Invoke(observations.List_Workers_By_State_Request("Idle", 1))
        self.assertIsNone(error)
        self.assertEqual(page.GetWorkerIdentifiers(), ("gpu",))

    def test_registered_faces_require_scoped_authorization(self):
        registry_type = import_module("modules.process.service.services.register-service.registry").Registry
        registry = registry_type()
        observations.register_services(registry, self.scheduler, observations.authorize_observation)
        service, metadata = registry.get_registered_by_id("get-work-unit")
        request = observations.Get_Work_Unit_Request(self.unit.GetWorkUnitIdentifier())
        response, error = service.Invoke(request)
        self.assertIsNone(response)
        self.assertIsInstance(error, PermissionError)
        with observations.observation_access(lambda action, req: action == "get-work-unit"):
            response, error = service.Invoke(request)
            self.assertIsNone(error)
            self.assertEqual(response.GetWorkUnitIdentifier(), self.unit.GetWorkUnitIdentifier())
        self.assertEqual(metadata.GetActionType(), "read")

    def test_default_registry_exposes_management_services(self):
        composition = import_module("modules.process.service.services.register-service.composition")
        def load_default(name):
            if name == "modules.process.scheduler.services.observations":
                return observations
            return SimpleNamespace(register_services=lambda registry: None)

        registry_type = import_module("modules.process.service.services.register-service.registry").Registry
        registry = registry_type()
        with patch.object(composition, "import_module", side_effect=load_default):
            composition.register_defaults(registry)
        service, _ = registry.get_registered_by_id("list-workers-by-state")
        request = observations.List_Workers_By_State_Request("Idle", 1)
        with observations.observation_access(lambda action, req: action == "list-workers-by-state"):
            response, error = service.Invoke(request)
        self.assertIsNone(error)
        self.assertIsNotNone(response.GetWorkerIdentifiers())


if __name__ == "__main__":
    unittest.main()
