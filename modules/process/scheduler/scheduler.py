# For license and copyright information please see the LEGAL file in the code repository
"""Python realization of the Process Scheduler contracts."""
from datetime import datetime, timedelta, timezone
from heapq import heapify, heappush
from itertools import count
from math import isfinite
from threading import Condition, RLock, Thread, current_thread
from time import monotonic
from types import GeneratorType
from weakref import WeakSet
from importlib import import_module

from modules.process.scheduler.primitive.execution_state import Execution_State
from modules.process.scheduler.primitive.weight import checked_weight

flow = import_module("modules.process.control-flow.flow")

Execution_Ready = Execution_State.Ready
Execution_Assigned = Execution_State.Assigned
Execution_Running = Execution_State.Running
Execution_Waiting = Execution_State.Waiting
Execution_Completed = Execution_State.Completed
Execution_Failed = Execution_State.Failed
Execution_Indeterminate = Execution_State.Indeterminate

_generators = WeakSet()
_generators_lock = RLock()


def _slice_seconds(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value) or value <= 0:
        raise ValueError("A time slice must be a positive finite duration")
    return value


def _deadline(value):
    if not isinstance(value, datetime) or value.utcoffset() is None:
        raise ValueError("A deadline must be a timezone-aware time point")
    return value


def _timeout(value):
    if not isinstance(value, timedelta) or value < timedelta(0):
        raise ValueError("A timeout must be a nonnegative duration")
    return value


def _utc_now():
    return datetime.now(timezone.utc)


class Execution:
    """One submission's state. Subclasses retain their own continuation."""

    def __init__(self):
        self._lock = RLock()
        self._state = Execution_Ready
        self._owner = None
        self._queued = False
        self._claim = None
        self._wait = None
        self._failure = None
        self._deadline = None
        self._timeout = None
        self._started = None

    def GetExecutionState(self):
        with self._lock:
            return self._state

    def GetWaitCondition(self):
        with self._lock:
            if self._state != Execution_Waiting:
                return None, ValueError("Execution is not waiting")
            return self._wait, None

    def GetExecutionFailure(self):
        with self._lock:
            return self._failure if self._state == Execution_Failed else None


class Execution_Assignment:
    """A single-use claim bound to the selected worker."""

    def __init__(self, execution, worker):
        self._execution = execution
        self._worker = worker
        self._used = False

    def GetExecution(self):
        return self._execution

    def _consume(self, worker):
        execution = self._execution
        with execution._lock:
            if (worker is not self._worker or self._used or execution._claim is not self
                    or execution._state != Execution_Assigned):
                raise ValueError("Invalid or already consumed execution assignment")
            self._used = True
            execution._state = Execution_Running
            return execution


class Work_Queue:
    def __init__(self, lock=None):
        self._lock = lock or RLock()
        self._entries = []
        self._sequence = count()

    def EnqueueExecution(self, execution, weight):
        try:
            weight = checked_weight(weight)
            with self._lock, execution._lock:
                if execution._queued:
                    return None
                if execution._state != Execution_Ready or execution._claim is not None:
                    raise ValueError("Only unclaimed ready executions can be queued")
                heappush(self._entries, (-weight, next(self._sequence), execution))
                execution._queued = True
            return None
        except Exception as error:
            return error

    def TakeExecution(self, worker):
        try:
            with self._lock:
                # A worker may support only some execution representations.
                for entry in sorted(self._entries):
                    execution = entry[2]
                    if not worker.CanExecute(execution):
                        continue
                    with execution._lock:
                        if execution._state != Execution_Ready or not execution._queued:
                            raise ValueError("Invalid ready queue entry")
                        self._entries.remove(entry)
                        heapify(self._entries)
                        assignment = Execution_Assignment(execution, worker)
                        execution._queued = False
                        execution._claim = assignment
                        execution._state = Execution_Assigned
                        return assignment, True, None
            return None, False, None
        except Exception as error:
            return None, False, error


class Scheduler:
    """Queue and assign independent executions, observing waiting conditions while idle."""

    def __init__(self, clock=monotonic, wall_clock=_utc_now):
        self._clock = clock
        self._wall_clock = wall_clock
        self._condition = Condition(RLock())
        self._queue = Work_Queue(self._condition)
        self._weights = {}
        self._waiting = {}
        self._watcher = None
        self._closed = False
        self._monitor_error = None

    def SubmitWork(self, work, weight):
        try:
            weight = checked_weight(weight)
            deadline, has_deadline = work.GetDeadline()
            timeout, has_timeout = work.GetTimeout()
            if not isinstance(has_deadline, bool) or not isinstance(has_timeout, bool):
                raise TypeError("Bound presence must be boolean")
            deadline = _deadline(deadline) if has_deadline else None
            timeout = _timeout(timeout) if has_timeout else None
            execution, error = work.CreateExecution()
            if error is not None:
                return None, error
            if not isinstance(execution, Execution):
                raise TypeError("Work must create a Python Execution realization")
            with self._condition, execution._lock:
                if self._closed:
                    raise ValueError("Scheduler is closed")
                if execution._owner is not None or execution._state != Execution_Ready:
                    raise ValueError("Each submission must create a fresh ready execution")
                execution._owner = self
                execution._deadline = deadline
                execution._timeout = timeout
                error = self._queue.EnqueueExecution(execution, weight)
                if error is not None:
                    execution._owner = None
                    return None, error
                self._weights[execution] = weight
                self._condition.notify_all()
                return execution, None
        except Exception as error:
            return None, error

    def _remaining(self, execution):
        limits = []
        if execution._deadline is not None:
            limits.append((execution._deadline - self._wall_clock()).total_seconds())
        if execution._timeout is not None and execution._started is not None:
            limits.append(execution._timeout.total_seconds() - (self._clock() - execution._started))
        return min(limits) if limits else None

    def _expire(self, execution):
        execution._claim = None
        execution._wait = None
        execution._state = Execution_Failed
        execution._failure = TimeoutError("Execution time bound expired")
        self._waiting.pop(execution, None)
        self._weights.pop(execution, None)
        self._condition.notify_all()

    def ReconsiderExecution(self, execution):
        try:
            with self._condition, execution._lock:
                if self._closed:
                    raise ValueError("Scheduler is closed")
                if execution._owner is not self:
                    raise ValueError("Execution belongs to another scheduler")
                if execution._state != Execution_Waiting:
                    return None
                remaining = self._remaining(execution)
                if remaining is not None and remaining <= 0:
                    self._expire(execution)
                    return None
                condition = self._waiting[execution]
                if not condition.IsReady():
                    return None
                execution._state = Execution_Ready
                execution._wait = None
                error = self._queue.EnqueueExecution(execution, self._weights[execution])
                if error is not None:
                    execution._state = Execution_Waiting
                    execution._wait = condition
                    return error
                del self._waiting[execution]
                self._condition.notify_all()
                return None
        except Exception as error:
            return error

    def _observe(self):
        with self._condition:
            while not self._closed:
                for execution in tuple(self._waiting):
                    error = self.ReconsiderExecution(execution)
                    if error is not None:
                        self._monitor_error = error
                self._condition.wait(timeout=0.01)

    def GetMonitorError(self):
        with self._condition:
            return self._monitor_error

    def _watch(self, execution):
        self._waiting[execution] = execution._wait
        if self._watcher is None:
            self._watcher = Thread(target=self._observe, name="scheduler-wakeups", daemon=True)
            self._watcher.start()
        self._condition.notify_all()

    def RunNext(self, worker, slice):
        latency = getattr(worker, "GetSuspensionLatency", None)
        if not callable(latency):
            return False, TypeError("A preemptive worker is required")
        try:
            if latency() < 0:
                raise ValueError("Suspension latency must be nonnegative")
        except Exception as error:
            return False, error
        return self._run_next(worker, slice)

    def RunNextCooperatively(self, worker, slice):
        return self._run_next(worker, slice)

    def _run_next(self, worker, slice):
        try:
            slice = _slice_seconds(slice)
            with self._condition:
                if self._closed:
                    raise ValueError("Scheduler is closed")
                assignment, found, error = self._queue.TakeExecution(worker)
                if error is not None or not found:
                    return False, error
                execution = assignment.GetExecution()
                with execution._lock:
                    if execution._started is None:
                        execution._started = self._clock()
                    remaining = self._remaining(execution)
                    if remaining is not None and remaining <= 0:
                        self._expire(execution)
                        return True, None
                    if remaining is not None:
                        slice = min(slice, remaining)
            try:
                state, error = worker.RunSlice(assignment, slice)
                with self._condition, execution._lock:
                    if error is not None:
                        raise error
                    if not assignment._used or execution._claim is not assignment:
                        raise ValueError("Worker did not consume its assignment")
                    if state not in (Execution_Ready, Execution_Waiting, Execution_Completed, Execution_Failed):
                        raise ValueError("Worker returned an invalid execution state")
                    if state == Execution_Waiting and not callable(getattr(execution._wait, "IsReady", None)):
                        raise ValueError("Waiting execution must provide a latched condition")
                    execution._claim = None
                    execution._state = state
                    remaining = self._remaining(execution)
                    if state in (Execution_Ready, Execution_Waiting) and remaining is not None and remaining <= 0:
                        self._expire(execution)
                        return True, None
                    if state == Execution_Ready:
                        error = self._queue.EnqueueExecution(execution, self._weights[execution])
                        if error is not None:
                            raise error
                    elif state == Execution_Waiting:
                        self._watch(execution)
                        self.ReconsiderExecution(execution)
                    else:
                        self._weights.pop(execution, None)
                    self._condition.notify_all()
                return True, None
            except BaseException as error:
                # The worker may still be executing. Never reassign an uncertain claim.
                with self._condition, execution._lock:
                    execution._claim = assignment
                    execution._state = Execution_Indeterminate
                if not isinstance(error, Exception):
                    raise
                return False, error
        except Exception as error:
            return False, error

    def Close(self):
        """Stop observing waits. In-flight assignments are not cancelled."""
        with self._condition:
            self._closed = True
            self._condition.notify_all()
            watcher = self._watcher
        if watcher is not None and watcher is not current_thread():
            watcher.join(timeout=1)


class Generator_Work_Unit:
    """Reusable factory for independent Python generator executions."""

    def __init__(self, factory):
        self._factory = factory
        self._bounds_lock = RLock()
        self._deadline = None
        self._timeout = None

    def GetDeadline(self):
        with self._bounds_lock:
            return self._deadline, self._deadline is not None

    def SetDeadline(self, value):
        try:
            value = _deadline(value)
            with self._bounds_lock:
                self._deadline = value
            return None
        except (TypeError, ValueError) as error:
            return error

    def ClearDeadline(self):
        with self._bounds_lock:
            self._deadline = None

    def GetTimeout(self):
        with self._bounds_lock:
            return self._timeout, self._timeout is not None

    def SetTimeout(self, value):
        try:
            value = _timeout(value)
            with self._bounds_lock:
                self._timeout = value
            return None
        except (TypeError, ValueError) as error:
            return error

    def ClearTimeout(self):
        with self._bounds_lock:
            self._timeout = None

    def CreateExecution(self):
        try:
            iterator = self._factory()
            if not isinstance(iterator, GeneratorType):
                raise TypeError("Work factory must return a generator")
            with _generators_lock:
                if iterator in _generators:
                    raise ValueError("Work factory reused a generator")
                _generators.add(iterator)
            return Generator_Execution(iterator), None
        except Exception as error:
            return None, error


class Generator_Execution(Execution):
    def __init__(self, iterator):
        super().__init__()
        self._iterator = iterator
        self._result = None
        self._flow_context = flow.Flow_Context()

    def GetResult(self):
        return self._result


class Generator_Worker:
    """Cooperative worker. A yield is a safe point and may carry a wait condition."""

    def __init__(self, clock=monotonic):
        self._clock = clock

    def CanExecute(self, execution):
        return isinstance(execution, Generator_Execution)

    def RunSlice(self, assignment, slice):
        slice = _slice_seconds(slice)
        execution = assignment._consume(self)
        if not self.CanExecute(execution):
            return None, TypeError("Worker cannot execute this representation")
        start = self._clock()
        try:
            while True:
                with flow._activate(execution._flow_context):
                    yielded = next(execution._iterator)
                if yielded is not None:
                    if not callable(getattr(yielded, "IsReady", None)):
                        raise TypeError("A yield must be a wait condition or a safe point")
                    execution._wait = yielded
                    return Execution_Waiting, None
                if self._clock() - start >= slice:
                    return Execution_Ready, None
        except StopIteration as finished:
            execution._result = finished.value
            return Execution_Completed, None
        except flow._Panic as panic:
            if panic.context is not execution._flow_context:
                raise
            execution._failure = panic.cause
            return Execution_Failed, None
        except flow._Halt as halt:
            if halt.context is not execution._flow_context:
                raise
            execution._failure = flow.HaltedExecution("Execution halted")
            return Execution_Failed, None
        except Exception as error:
            execution._failure = error
            return Execution_Failed, None
