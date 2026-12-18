# For license and copyright information please see the LEGAL file in the code repository
"""Execution adapter for service calls in a consuming runtime."""
from contextlib import contextmanager
from contextvars import ContextVar
from collections import deque
from functools import wraps
from threading import RLock

from modules.process.scheduler.primitive.weight import checked_weight
from modules.process.scheduler.scheduler import Caller_Scheduler, Cooperative_Worker, Work_Unit_State
from modules.process.scheduler.adapters.callable_work import Callable_Work_Unit
from modules.process.scheduler.synchronous_admission import Synchronous_Admission

_weight = ContextVar("service_invocation_weight", default=None)
_incoming = ContextVar("service_incoming_binding", default=None)
_policy = ContextVar("service_scheduling_policy", default=None)


def current_weight():
    return _weight.get()


def service_scheduler():
    return _default_driver.scheduler


@contextmanager
def use_scheduler(scheduler):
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


class _Returned_Service_Error(Exception):
    def __init__(self, result):
        self.result = result


class Service_Driver:
    """A synchronous execution adapter owned by the consuming runtime."""
    def __init__(self):
        self.scheduler = Caller_Scheduler()
        self.admission = Synchronous_Admission()
        self._history = deque()
        self._history_lock = RLock()
        self._workers = []
        self._leased_workers = set()

    def _acquire_worker(self):
        with self._history_lock:
            for worker in self._workers:
                identity = worker.GetWorkerIdentifier()
                if (identity not in self._leased_workers
                        and worker.GetWorkerState() == "Idle"):
                    self._leased_workers.add(identity)
                    return worker
            worker = Cooperative_Worker()
            self.scheduler.RegisterWorker(worker)
            self._workers.append(worker)
            self._leased_workers.add(worker.GetWorkerIdentifier())
            return worker

    def _release_worker(self, worker):
        with self._history_lock:
            self._leased_workers.discard(worker.GetWorkerIdentifier())

    def Run(self, make_unit):
        unit = make_unit()
        try:
            def execute():
                worker = self._acquire_worker()
                try:
                    self.scheduler._register_on_caller(unit, worker)
                    state = unit.GetWorkUnitState()
                    if state == Work_Unit_State.Failed:
                        error = unit._local_failure()
                        if isinstance(error, _Returned_Service_Error):
                            return error.result
                        raise error
                    if state != Work_Unit_State.Completed:
                        raise RuntimeError("Synchronous service did not complete")
                    return unit.GetResult()
                finally:
                    self._release_worker(worker)

            admission = self.admission if self is _management_driver else (_policy.get() or self.admission)
            return admission(unit.GetWeight(), execute)
        except BaseException:
            if unit is not None and unit._owner is self.scheduler and unit.GetWorkUnitState() in (
                    Work_Unit_State.Ready, Work_Unit_State.Waiting):
                unit.Assign__Work_Unit_State(Work_Unit_State.Cancelled)
            raise
        finally:
            if unit.GetWorkUnitState() in (Work_Unit_State.Completed, Work_Unit_State.Cancelled, Work_Unit_State.Failed):
                with self._history_lock:
                    self._history.append(unit.GetWorkUnitIdentifier())
                    while len(self._history) > 256:
                        self.scheduler._forget(self._history.popleft())


_default_driver = Service_Driver()
_management_driver = Service_Driver()


def schedule_service_call(service, request, operation, *, incoming=False, driver=None, identifier=None):
    """Bind a caller-owned operation to generic work for this invocation."""
    def make_unit():
        def run():
            weight_token = _weight.set(service_weight(service))
            incoming_token = _incoming.set([service, request, True] if incoming else None)
            try:
                result = operation()
                if isinstance(result, tuple) and len(result) == 2 and isinstance(result[1], BaseException):
                    raise _Returned_Service_Error(result)
                return result
            finally:
                _incoming.reset(incoming_token)
                _weight.reset(weight_token)

        return Callable_Work_Unit(run, service_weight(service), identifier=identifier)

    return (driver or _default_driver).Run(make_unit)


def invoke_service(service, request, *, weight=None):
    """Invoke with the declared weight, including for incoming dispatch."""
    declared = service_weight(service)
    if weight is not None and checked_weight(weight) != declared:
        raise ValueError("Registered weight must match Service weight")
    invoke = service.Invoke
    if getattr(invoke, "__service_invocation__", False):
        return invoke(request)
    return schedule_service_call(service, request, lambda: invoke(request))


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
        return schedule_service_call(service, request, lambda: invoke(service, *args, **kwargs), driver=driver)
    wrapped.__service_raw__ = invoke
    wrapped.__service_invocation__ = True
    wrapped.__service_driver__ = driver
    return wrapped


def service_invocation(invoke):
    return _service_invocation(invoke)


def management_invocation(invoke):
    """Use independent admission for management services."""
    return _service_invocation(invoke, _management_driver)
