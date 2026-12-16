# For license and copyright information please see the LEGAL file in the code repository
from contextlib import contextmanager
from contextvars import ContextVar
from functools import wraps
from modules.process.scheduler.synchronous_admission import Synchronous_Admission

from modules.process.scheduler.primitive.weight import checked_weight

_weight = ContextVar("service_invocation_weight", default=None)
_default_scheduler = Synchronous_Admission()
_scheduler = ContextVar("service_scheduler", default=_default_scheduler)


def current_weight():
    """Return the weight of the current service invocation, if any."""
    return _weight.get()


@contextmanager
def use_scheduler(scheduler):
    """Use a scheduling policy for invocations in this context."""
    if not callable(scheduler):
        raise TypeError("Scheduler must be callable")
    token = _scheduler.set(scheduler)
    try:
        yield
    finally:
        _scheduler.reset(token)


def service_weight(service):
    getter = getattr(service, "GetWeight", None)
    if not callable(getter):
        raise TypeError("Service must provide GetWeight")
    return checked_weight(getter())


def _with_weight(weight, operation):
    token = _weight.set(weight)
    try:
        return operation()
    finally:
        _weight.reset(token)


def _schedule(weight, operation):
    def execute():
        return _with_weight(weight, operation)

    scheduler = _scheduler.get()
    return scheduler(weight, execute)


def invoke_service(service, request, *, weight=None):
    """Invoke using the Service's declared weight, including for incoming calls."""
    declared = service_weight(service)
    if weight is not None and checked_weight(weight) != declared:
        raise ValueError("Registered weight must match Service weight")
    invoke = service.Invoke
    if getattr(invoke, "__service_invocation__", False):
        return invoke(request)
    return _schedule(declared, lambda: invoke(request))


def service_invocation(invoke):
    """Schedule a direct local Invoke with the Service's declared weight."""
    @wraps(invoke)
    def wrapped(service, *args, **kwargs):
        return _schedule(service_weight(service), lambda: invoke(service, *args, **kwargs))
    wrapped.__service_invocation__ = True
    return wrapped
