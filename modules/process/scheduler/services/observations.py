# For license and copyright information please see the LEGAL file in the code repository
"""Scheduler-owned observation services. The composition supplies authorization."""
from dataclasses import dataclass
from contextlib import contextmanager
from contextvars import ContextVar
from importlib import import_module
from modules.process.scheduler.primitive.weight import Weight_Normal
from modules.process.service.invocation import management_invocation

_access = ContextVar("scheduler_observation_access", default=None)


@contextmanager
def observation_access(authorize):
    """Bind the caller's authorization capability for the current request."""
    if not callable(authorize):
        raise TypeError("An authorization capability is required")
    token = _access.set(authorize)
    try:
        yield
    finally:
        _access.reset(token)


def authorize_observation(action, request):
    authorize = _access.get()
    return authorize is not None and authorize(action, request) is True


@dataclass(frozen=True)
class Get_Work_Unit_Request:
    work_id: str

    def GetWorkUnitIdentifier(self):
        return self.work_id


@dataclass(frozen=True)
class Get_Worker_Request:
    worker_id: str

    def GetWorkerIdentifier(self):
        return self.worker_id


@dataclass(frozen=True)
class List_Work_Units_By_State_Request:
    state: object
    limit: int
    cursor: object = None

    def GetWorkState(self):
        return self.state

    def GetLimit(self):
        return self.limit

    def GetCursor(self):
        return self.cursor


@dataclass(frozen=True)
class List_Workers_By_State_Request:
    state: object
    limit: int
    cursor: object = None

    def GetWorkerState(self):
        return self.state

    def GetLimit(self):
        return self.limit

    def GetCursor(self):
        return self.cursor


@dataclass(frozen=True)
class Get_Work_Unit_Response:
    snapshot: object

    def GetWorkSnapshot(self):
        return self.snapshot


@dataclass(frozen=True)
class Get_Worker_Response:
    snapshot: object

    def GetWorkerSnapshot(self):
        return self.snapshot


@dataclass(frozen=True)
class List_Work_Units_By_State_Response:
    page: object

    def GetWorkUnitIdentifiers(self):
        return self.page.ids

    def GetNextCursor(self):
        return self.page.cursor


@dataclass(frozen=True)
class List_Workers_By_State_Response:
    page: object

    def GetWorkerIdentifiers(self):
        return self.page.ids

    def GetNextCursor(self):
        return self.page.cursor


class Observation_Service:
    def __init__(self, scheduler, authorize):
        if not callable(authorize):
            raise TypeError("An authorization capability is required")
        self.scheduler = scheduler
        self.authorize = authorize

    def GetServiceIdentifier(self):
        return self.identifier

    def GetTypeIdentifier(self):
        return self.identifier

    def GetActionType(self):
        return "read"

    def GetWeight(self):
        return Weight_Normal

    def _read(self, request, request_type, operation):
        try:
            if not isinstance(request, request_type):
                raise TypeError("Incorrect observation request type")
            if self.authorize(self.identifier, request) is not True:
                raise PermissionError("Scheduler observation is not authorized")
            return operation(), None
        except (KeyError, TypeError, ValueError, PermissionError) as error:
            return None, error


class Get_Work_Unit(Observation_Service):
    identifier = "get-work-unit"

    @management_invocation
    def Invoke(self, request):
        return self._read(request, Get_Work_Unit_Request, lambda:
            Get_Work_Unit_Response(self.scheduler.GetWorkUnit(request.GetWorkUnitIdentifier())))

    def HandleIncoming(self, socket, request):
        return self.Invoke(request)


class Get_Worker(Observation_Service):
    identifier = "get-worker"

    @management_invocation
    def Invoke(self, request):
        return self._read(request, Get_Worker_Request, lambda:
            Get_Worker_Response(self.scheduler.GetWorker(request.GetWorkerIdentifier())))

    def HandleIncoming(self, socket, request):
        return self.Invoke(request)


class List_Work_Units_By_State(Observation_Service):
    identifier = "list-work-units-by-state"

    @management_invocation
    def Invoke(self, request):
        return self._read(request, List_Work_Units_By_State_Request, lambda:
            List_Work_Units_By_State_Response(self.scheduler.ListWorkUnitsByState(
                request.GetWorkState(), request.GetLimit(), request.GetCursor())))

    def HandleIncoming(self, socket, request):
        return self.Invoke(request)


class List_Workers_By_State(Observation_Service):
    identifier = "list-workers-by-state"

    @management_invocation
    def Invoke(self, request):
        return self._read(request, List_Workers_By_State_Request, lambda:
            List_Workers_By_State_Response(self.scheduler.ListWorkersByState(
                request.GetWorkerState(), request.GetLimit(), request.GetCursor())))

    def HandleIncoming(self, socket, request):
        return self.Invoke(request)


def register_services(registrar, scheduler, authorize):
    """Enroll the four faces using the caller's registration and access capabilities."""
    registration = import_module("modules.process.service.services.register-service.registration").Service_Registration
    error_type = import_module("modules.process.error.error").Error
    faces = (
        (Get_Work_Unit, Get_Work_Unit_Request, Get_Work_Unit_Response),
        (Get_Worker, Get_Worker_Request, Get_Worker_Response),
        (List_Work_Units_By_State, List_Work_Units_By_State_Request, List_Work_Units_By_State_Response),
        (List_Workers_By_State, List_Workers_By_State_Request, List_Workers_By_State_Response),
    )
    for service, request_type, response_type in faces:
        handler = service(scheduler, authorize)
        metadata = registration(handler.GetServiceIdentifier(), handler.GetActionType(),
                                request_type, response_type, error_type, handler.GetWeight())
        refusal = registrar.register(metadata, handler)
        if refusal is not None:
            if isinstance(refusal, BaseException):
                raise refusal
            raise RuntimeError("Scheduler service registration was refused")
