# For license and copyright information please see the LEGAL file in the code repository
"""Bind each service call to an independently scheduled Work_Unit."""
from contextlib import contextmanager
from contextvars import ContextVar
from collections import deque
from functools import wraps
from threading import RLock
from uuid import uuid4

from modules.process.scheduler.primitive.weight import checked_weight
from modules.process.scheduler.scheduler import (
    Cooperative_Worker, Scheduler, Scheduling_Policy, Work_State, Work_Unit,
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


class Bound_Service(Work_Unit):
    """A request-bound Service. The prototype and ingress socket remain retained."""
    def __init__(self, service, request, socket, incoming, operation):
        super().__init__(service_weight(service))
        self.service = service
        self.request = request
        self.socket = socket
        self.incoming = incoming
        self._operation = operation

    def _resume(self, assignment, worker_id):
        weight_token = _weight.set(self.GetWeight())
        incoming_token = _incoming.set([self.service, self.request, True] if self.incoming else None)
        try:
            self._result = self._operation()
            return Work_State.Completed
        except Exception as error:
            self._failure = error
            return Work_State.Failed
        finally:
            self._operation = None
            self.service = None
            self.request = None
            self.socket = None
            _incoming.reset(incoming_token)
            _weight.reset(weight_token)


class Service_Driver:
    """A synchronous adapter. Each caller supplies a logical worker slot.

    Admission bounds parallel callers. Nested calls borrow the paused caller's
    slot. Other adapters can choose different scheduling and placement policies.
    """
    def __init__(self):
        self.scheduler = Scheduler()
        self.admission = Synchronous_Admission()
        self._history = deque()
        self._history_lock = RLock()

    def Run(self, unit):
        worker = Cooperative_Worker("service-caller-" + str(uuid4()))
        self.scheduler.RegisterWorker(worker)

        def execute():
            while unit.GetWorkState() == Work_State.Ready:
                if not self.scheduler.RunNext(worker, 1):
                    raise RuntimeError("Service work is not eligible")
            state = unit.GetWorkState()
            if state == Work_State.Failed:
                raise unit.GetWorkFailure()
            if state != Work_State.Completed:
                raise RuntimeError("Synchronous service did not complete")
            return unit.GetResult()

        # Reserve a distinct logical slot for this synchronous invocation.
        # The placement is supplied by this adapter alone.
        try:
            self.scheduler.SubmitWithPolicy(unit, Scheduling_Policy(worker_id=worker.GetWorkerID()))
            admission = self.admission if self is _management_driver else (_policy.get() or self.admission)
            return admission(unit.GetWeight(), execute)
        except BaseException:
            if unit.GetWorkState() != Work_State.Registered:
                self.scheduler.RequestCancellation(unit.GetWorkUnitID())
            raise
        finally:
            if self.scheduler.GetWorker(worker.GetWorkerID()).state == "Idle":
                self.scheduler.UnregisterWorker(worker.GetWorkerID())
            if unit.GetWorkState() in (Work_State.Completed, Work_State.Cancelled, Work_State.Failed):
                with self._history_lock:
                    self._history.append(unit.GetWorkUnitID())
                    while len(self._history) > 256:
                        self.scheduler._forget(self._history.popleft())


_default_driver = Service_Driver()
_management_driver = Service_Driver()


def _schedule(service, request, socket, incoming, operation, driver=None):
    return (driver or _default_driver).Run(Bound_Service(service, request, socket, incoming, operation))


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
    wrapped.__service_invocation__ = True
    wrapped.__service_driver__ = driver
    return wrapped


def service_invocation(invoke):
    return _service_invocation(invoke)


def management_invocation(invoke):
    """Use independent admission for management services."""
    return _service_invocation(invoke, _management_driver)
