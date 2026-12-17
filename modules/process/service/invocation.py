# For license and copyright information please see the LEGAL file in the code repository
"""Bind each service call to an independently scheduled Work_Unit."""
from contextlib import contextmanager
from contextvars import ContextVar
from collections import deque
from functools import wraps
from threading import RLock

from modules.process.scheduler.primitive.weight import checked_weight
from modules.process.scheduler.scheduler import (
    Caller_Scheduler, Cooperative_Worker, Scheduling_Policy, Work_State, Work_Unit,
)
from modules.process.scheduler.synchronous_admission import Synchronous_Admission

_weight = ContextVar("service_invocation_weight", default=None)
_incoming = ContextVar("service_incoming_binding", default=None)
_policy = ContextVar("service_scheduling_policy", default=None)


def current_weight():
    return _weight.get()


def service_scheduler():
    """The scheduler observed by the default synchronous service driver."""
    return _default_driver.scheduler


@contextmanager
def use_scheduler(scheduler):
    """Select a synchronous admission policy for this context."""
    if not callable(scheduler):
        raise TypeError("Scheduler must be callable")
    token = _policy.set(scheduler)
    try:
        yield
    finally:
        _policy.reset(token)


def service_weight(service):
    getter = getattr(service, "GetWeight", None)
    if not callable(getter):
        raise TypeError("Service must provide GetWeight")
    return checked_weight(getter())


class Service_Work_Unit(Work_Unit):
    """One invocation bound separately from the reusable Service."""
    def __init__(self, *, identifier=None):
        self._bound = False
        self._subject_identifier = identifier
        self._lock = self._binding_lock = RLock()
        self._owner = None

    def GetWorkUnitIdentifier(self):
        if not self._bound:
            raise ValueError("Service work unit is not bound")
        return super().GetWorkUnitIdentifier()

    def Bind__Service(self, service, request, policy):
        invoke = service.Invoke
        raw = getattr(invoke, "__service_raw__", None)
        operation = (lambda: raw(service, request)) if raw is not None else (lambda: invoke(request))
        self._bind(service, request, policy, operation, False)

    def _bind(self, service, request, policy, operation, incoming):
        with self._binding_lock:
            if self._bound:
                raise ValueError("A service work unit can only be bound once")
            super().__init__(service_weight(service), policy=policy, identifier=self._subject_identifier)
            self.service, self.request = service, request
            self._operation, self._incoming_call = operation, incoming
            self._bound = True

    def Get__Response(self):
        if not self._bound or self.GetWorkState() != Work_State.Completed:
            return None, False
        result = self.GetResult()
        if isinstance(result, tuple) and len(result) == 2 and result[1] is None:
            result = result[0]
        return result, True

    def _resume(self):
        weight_token = _weight.set(self.GetWeight())
        incoming_token = _incoming.set([self.service, self.request, True] if self._incoming_call else None)
        try:
            self._result = self._operation()
            if (isinstance(self._result, tuple) and len(self._result) == 2
                    and isinstance(self._result[1], BaseException)):
                self._failure = self._result[1]
                return Work_State.Failed
            return Work_State.Completed
        except Exception as error:
            self._failure = error
            return Work_State.Failed
        finally:
            self._operation = self.service = self.request = None
            _incoming.reset(incoming_token)
            _weight.reset(weight_token)


class Service_Driver:
    """A synchronous adapter. Each caller supplies a logical worker slot.

    Admission bounds parallel callers. Nested calls borrow the paused caller's
    slot. Other adapters can choose different scheduling and placement policies.
    """
    def __init__(self):
        self.scheduler = Caller_Scheduler()
        self.admission = Synchronous_Admission()
        self._history = deque()
        self._history_lock = RLock()

    def Run(self, make_unit):
        worker = Cooperative_Worker()
        self.scheduler.RegisterWorker(worker)
        unit = None
        try:
            policy = Scheduling_Policy(worker_id=worker.GetWorkerIdentifier())
            unit = make_unit(policy)

            def execute():
                self.scheduler.RegisterWork(unit)
                state = unit.GetWorkState()
                if state == Work_State.Failed:
                    result = unit._result
                    if isinstance(result, tuple) and len(result) == 2 and result[1] is unit.GetWorkFailure():
                        return result
                    raise unit.GetWorkFailure()
                if state != Work_State.Completed:
                    raise RuntimeError("Synchronous service did not complete")
                result, present = unit.Get__Response()
                if not present:
                    raise RuntimeError("Service response is unavailable")
                return unit.GetResult()

            admission = self.admission if self is _management_driver else (_policy.get() or self.admission)
            return admission(unit.GetWeight(), execute)
        except BaseException:
            if unit is not None and unit._owner is self.scheduler and unit.GetWorkState() in (
                    Work_State.Ready, Work_State.Waiting):
                self.scheduler.UnregisterWork(unit.GetWorkUnitIdentifier())
            raise
        finally:
            if worker.GetWorkerState() == "Idle":
                self.scheduler.UnregisterWorker(worker.GetWorkerIdentifier())
            if unit is not None and unit.GetWorkState() in (Work_State.Completed, Work_State.Cancelled, Work_State.Failed):
                with self._history_lock:
                    self._history.append(unit.GetWorkUnitIdentifier())
                    while len(self._history) > 256:
                        self.scheduler._forget(self._history.popleft())


_default_driver = Service_Driver()
_management_driver = Service_Driver()


def _schedule(service, request, socket, incoming, operation, driver=None):
    def make_unit(policy):
        unit = Service_Work_Unit()
        if incoming:
            # Only the designated ingress path calls this private binding.
            unit._bind(service, request, policy, operation, True)
        else:
            unit._bind(service, request, policy, operation, False)
        return unit

    return (driver or _default_driver).Run(make_unit)


def invoke_service(service, request, *, weight=None):
    """Invoke with the declared weight, including for incoming dispatch."""
    declared = service_weight(service)
    if weight is not None and checked_weight(weight) != declared:
        raise ValueError("Registered weight must match Service weight")
    invoke = service.Invoke
    if getattr(invoke, "__service_invocation__", False):
        return invoke(request)
    return _schedule(service, request, None, False, lambda: invoke(request))


def invoke_incoming(service, socket, request):
    """Schedule ingress before calling the service's incoming handler."""
    driver = getattr(service.Invoke, "__service_driver__", None)
    return _schedule(service, request, socket, True, lambda: service.HandleIncoming(socket, request), driver)


def _service_invocation(invoke, driver=None):
    """Schedule a direct local Invoke with the Service's declared weight."""
    @wraps(invoke)
    def wrapped(service, *args, **kwargs):
        request = args[0] if args else kwargs.get("request")
        binding = _incoming.get()
        if binding is not None and binding[2] and binding[0] is service and binding[1] is request:
            # HandleIncoming commonly delegates to Invoke for the same request.
            # Consume that delegation once. Further calls are new work.
            binding[2] = False
            token = _incoming.set(None)
            try:
                return invoke(service, *args, **kwargs)
            finally:
                _incoming.reset(token)
        return _schedule(service, request, None, False, lambda: invoke(service, *args, **kwargs), driver)
    wrapped.__service_raw__ = invoke
    wrapped.__service_invocation__ = True
    wrapped.__service_driver__ = driver
    return wrapped


def service_invocation(invoke):
    return _service_invocation(invoke)


def management_invocation(invoke):
    """Use independent admission for management services."""
    return _service_invocation(invoke, _management_driver)
