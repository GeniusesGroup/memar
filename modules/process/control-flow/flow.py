# For license and copyright information please see the LEGAL file in the code repository
"""Generator-based realization of scoped control flow."""
from contextlib import contextmanager
from contextvars import ContextVar

_active = ContextVar("active_flow_context", default=None)


class _Panic(BaseException):
    def __init__(self, context, cause):
        self.context = context
        self.cause = cause


class _Halt(BaseException):
    def __init__(self, context):
        self.context = context


class HaltedExecution(Exception):
    """The execution ended through Halt."""


class Flow_ExecutionID:
    """Opaque identity of one flow execution."""


def current_flow_context():
    return _active.get()


@contextmanager
def _activate(context):
    token = _active.set(context)
    try:
        yield
    finally:
        _active.reset(token)


class Flow_Context:
    """A context bound to one execution's continuation."""

    def __init__(self):
        self._identity = Flow_ExecutionID()

    def GetFlowExecutionID(self):
        return self._identity

    def _invalid(self):
        if _active.get() is not self:
            return ValueError("Flow context is inactive or belongs to another execution")
        return None

    def Panic(self, cause):
        error = self._invalid()
        if error is not None:
            return error
        if not isinstance(cause, Exception):
            return TypeError("A panic requires an error")
        raise _Panic(self, cause)

    def Halt(self):
        error = self._invalid()
        if error is not None:
            return error
        raise _Halt(self)

    def WithPanicRecovery(self, scope, handler):
        error = self._invalid()
        if error is not None:
            return error
        if not callable(getattr(scope, "RunScope", None)) or not callable(getattr(handler, "Recover", None)):
            return TypeError("A flow scope and recovery handler are required")
        try:
            return (yield from scope.RunScope(self))
        except _Panic as panic:
            if panic.context is not self:
                raise
            cause = panic.cause
        return (yield from handler.Recover(self, cause))


class Flow_Scope:
    """Invoke a generator scope in its supplied live context."""

    def __init__(self, body):
        self._body = body

    def RunScope(self, context):
        error = context._invalid()
        if error is not None:
            return error
        return (yield from self._body(context))


class Panic_Recovery:
    """Invoke the handler for a transferred panic cause."""

    def __init__(self, body):
        self._body = body

    def Recover(self, context, cause):
        error = context._invalid()
        if error is not None:
            return error
        return (yield from self._body(context, cause))
