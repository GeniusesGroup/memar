# For license and copyright information please see the LEGAL file in the code repository
"""Cooperative realization of the Process Scheduler contracts."""
from dataclasses import dataclass, field, replace
from bisect import bisect_left, insort
from datetime import datetime, timedelta, timezone
from importlib import import_module
from threading import RLock, Thread, Event, current_thread
import logging
from contextvars import ContextVar
from time import monotonic, time_ns
from weakref import WeakSet, ref

from modules.process.scheduler.primitive.weight import checked_weight
from modules.process.scheduler.config.scheduler import (
    MAX_TIME_SLICE, UNFINISHED_QUEUE_POLICY, SELECTION_POLICY, PRESERVE_RESOURCE_ORDER,
)
from modules.identity.identifier.generator import CandidateGenerator

_identifier_generator = None
_identifier_lock = RLock()


def _new_identifier():
    global _identifier_generator
    with _identifier_lock:
        if _identifier_generator is None:
            _identifier_generator = CandidateGenerator(max_rollback_ticks=1_000_000_000,
                                                       max_per_tick=1 << 32)
        return _identifier_generator.generate(time_ns())


flow = import_module("modules.process.control-flow.flow")
_generators = WeakSet()
_generators_lock = RLock()


@dataclass(frozen=True)
class _Failure_Description:
    type_name: str
    message: str


@dataclass(frozen=True)
class Work_State:
    phase: str
    failure: object = field(default=None, compare=False, hash=False)

    def Get__Failure(self):
        return self.failure, self.failure is not None


for _phase in ("Ready", "Running", "Waiting", "InFlight", "Completed",
               "Cancelled", "Failed", "Indeterminate"):
    setattr(Work_State, _phase, Work_State(_phase))
Work_State.ALL = tuple(getattr(Work_State, phase) for phase in (
    "Ready", "Running", "Waiting", "InFlight", "Completed", "Cancelled", "Failed", "Indeterminate"))


TERMINAL = {Work_State.Completed, Work_State.Cancelled, Work_State.Failed, Work_State.Indeterminate}


def _identifier_value(value):
    """Accept canonical immutable identifier values in this Python adapter."""
    if value is None or type(value) in (int, str, bytes):
        return value
    if type(value) is tuple:
        return tuple(_identifier_value(part) for part in value)
    raise TypeError("Identifiers must be canonical immutable values")


def _condition(condition):
    if not callable(getattr(condition, "IsReady", None)):
        raise TypeError("A latched wait condition is required")
    return condition


def _ready(condition):
    value = _condition(condition).IsReady()
    if type(value) is not bool:
        raise TypeError("A wait condition must return a boolean")
    return value


@dataclass(frozen=True)
class Scheduler_Work_Unit:
    edge_id: object
    scheduler_id: object
    work_id: object
    started: object
    ended: object = None
    end_state: object = None

    def GetEdgeIdentifier(self):
        return self.edge_id

    def GetSchedulerIdentifier(self):
        return self.scheduler_id

    def GetWorkUnitIdentifier(self):
        return self.work_id

    def Get__Start(self):
        return self.started

    def Get__End(self):
        return self.ended, self.ended is not None

    def Get__End_State(self):
        return self.end_state, self.end_state is not None


@dataclass(frozen=True)
class Work_Unit_Worker:
    edge_id: object
    work_id: object
    worker_id: object
    started: object
    ended: object = None
    outcome: object = None

    def GetEdgeIdentifier(self):
        return self.edge_id

    def GetWorkUnitIdentifier(self):
        return self.work_id

    def GetWorkerIdentifier(self):
        return self.worker_id

    def Get__Start(self):
        return self.started

    def Get__End(self):
        return self.ended, self.ended is not None

    def Get__Outcome(self):
        return self.outcome, self.outcome is not None


@dataclass(frozen=True)
class _Page:
    ids: tuple
    cursor: object


_execution = ContextVar("scheduler_execution", default=None)


class _Dispatch:
    """Private authority for one access interval."""
    def __init__(self, unit, worker):
        self.unit, self.worker = unit, worker
        self.worker_used = self.work_used = False
        self.result = None
        self.active = True
        self.lock = RLock()

    def enter_worker(self, worker, unit):
        with self.lock:
            if not self.active or self.worker is not worker or self.unit is not unit or self.worker_used:
                raise ValueError("Worker has no current execution authority")
            self.worker_used = True

    def enter_work(self, unit):
        with self.lock:
            if not self.active or self.unit is not unit or not self.worker_used or self.work_used:
                raise ValueError("Work has no current execution authority")
            self.work_used = True

    def finish_work(self, state):
        with self.lock:
            self.result = state


class Work_Unit:
    """One invocation. Its continuation and result remain with the unit."""
    def __init__(self, weight, *, worker_id=None, hardware_id=None, exclusive_id=None,
                 deadline=None, timeout=None, minimum=None, identifier=None):
        self._id = _new_identifier() if identifier is None else identifier
        _identifier_value(self._id)
        self._weight = checked_weight(weight)
        self._worker_id = _identifier_value(worker_id)
        self._hardware_id = _identifier_value(hardware_id)
        self._exclusive_id = _identifier_value(exclusive_id)
        self._deadline, self._timeout = deadline, timeout
        self._minimum = timedelta(0) if minimum is None else minimum
        self._lock = RLock()
        self._owner = None
        self._generation = 0
        self._started = None
        self._bounds_clock = monotonic
        self._wall_clock = lambda: datetime.now(timezone.utc)
        self._slice_seconds = MAX_TIME_SLICE
        self._state = Work_State.Ready
        self._wait = self._failure = self._result = self._dependency_error = None
        self._flight_conditions = []

    def GetWorkUnitIdentifier(self):
        return self._id

    def GetWeight(self):
        return self._weight

    def Get__RequiredWorkerIdentifier(self):
        return self._worker_id, self._worker_id is not None

    def Get__RequiredHardwareIdentifier(self):
        return self._hardware_id, self._hardware_id is not None

    def Get__ExclusiveResourceIdentifier(self):
        return self._exclusive_id, self._exclusive_id is not None

    def GetMinimumProcessingTime(self):
        return self._minimum

    def Get__Deadline(self):
        return self._deadline, self._deadline is not None

    def Get__Timeout(self):
        return self._timeout, self._timeout is not None

    def GetWorkState(self):
        with self._lock:
            if self._state in (Work_State.Failed, Work_State.Indeterminate) and self._failure is not None:
                try:
                    message = str(self._failure)
                except Exception:
                    message = "Failure details unavailable"
                return replace(self._state, failure=_Failure_Description(type(self._failure).__name__, message))
            return self._state

    def GetWaitCondition(self):
        with self._lock:
            if self._wait is None:
                raise ValueError("Work has not published a wait condition")
            return self._wait

    def GetResult(self):
        with self._lock:
            if self._state != Work_State.Completed:
                raise ValueError("Work has not completed")
            return self._result

    def _set_state(self, state):
        with self._lock:
            self._state = state

    def _remaining(self):
        limits = []
        if self._deadline is not None:
            limits.append((self._deadline - self._wall_clock()).total_seconds())
        if self._timeout is not None and self._started is not None:
            limits.append(self._timeout.total_seconds() - (self._bounds_clock() - self._started))
        return min(limits) if limits else None

    def _check_bounds(self, minimum=False):
        remaining = self._remaining()
        if remaining is not None and (remaining <= 0 or
                (minimum and remaining < self._minimum.total_seconds())):
            raise TimeoutError("Work time bound is insufficient")

    def Execute(self):
        authority = _execution.get()
        if authority is None:
            raise ValueError("Work has no current execution authority")
        with self._lock:
            if self._state != Work_State.Running:
                raise ValueError("Work is not running")
            authority.enter_work(self)
        try:
            if self._dependency_error is not None:
                raise self._dependency_error
            self._check_bounds(minimum=True)
        except Exception as error:
            self._failure = error
            self._at_bound_failure()
            state = Work_State.Failed
        else:
            state = self._resume()
        authority.finish_work(state)
        return state

    def _at_bound_failure(self):
        pass

    def _resume(self):
        raise NotImplementedError


class Work_Unit_Wait:
    """Wait for confirmed termination of one unit."""
    def __init__(self, unit):
        self._unit = unit

    def GetDependencyWorkUnitIdentifier(self):
        return self._unit.GetWorkUnitIdentifier()

    def IsReady(self):
        return self._unit.GetWorkState() in (Work_State.Completed, Work_State.Failed, Work_State.Cancelled)


class Cooperative_Worker:
    """A logical slot that executes supported work at cooperative safe points."""
    def __init__(self, worker_id=None, *, hardware_identifier=None):
        self._id = _new_identifier() if worker_id is None else worker_id
        _identifier_value(self._id)
        self._hardware_identifier = _identifier_value(hardware_identifier)
        self._lock = RLock()
        self._owner = None
        self._state = "Idle"

    def GetWorkerIdentifier(self):
        return self._id

    def GetWorkerState(self):
        with self._lock:
            return self._state

    def _supports_placement(self, hardware_id):
        # A reference to hardware does not establish placement on it.
        return False

    def _supports_work(self, unit):
        return isinstance(unit, Work_Unit)

    def ValidateWork(self, unit):
        worker_id, required = unit.Get__RequiredWorkerIdentifier()
        hardware_id, placement = unit.Get__RequiredHardwareIdentifier()
        if required and worker_id != self.GetWorkerIdentifier():
            raise ValueError("Worker does not match the required slot")
        if placement and not self._supports_placement(hardware_id):
            raise ValueError("Worker cannot guarantee the required placement")
        if not self._supports_work(unit):
            raise ValueError("Worker cannot execute the work")

    def Dispatch(self, unit):
        authority = _execution.get()
        if authority is None:
            raise ValueError("Worker has no current execution authority")
        authority.enter_worker(self, unit)
        return unit.Execute()

    def _bind(self, owner):
        with self._lock:
            if self._owner is not None:
                raise ValueError("Worker belongs to another scheduler")
            self._owner = owner

    def _unbind(self, owner):
        with self._lock:
            if self._owner is not owner or self._state not in ("Idle", "Unavailable"):
                raise ValueError("Worker cannot be unregistered")
            self._owner = None

    def _set_state(self, state):
        with self._lock:
            self._state = state


class Generator_Work_Unit(Work_Unit):
    def __init__(self, factory, weight, clock=monotonic, **requirements):
        super().__init__(weight, **requirements)
        self._factory = factory
        self._iterator = None
        self._clock = clock
        self._flow_context = flow.Flow_Context()

    def _prepare(self):
        if self._iterator is not None:
            return
        iterator = self._factory()
        if iter(iterator) is not iterator:
            raise TypeError("Work factory must return an iterator")
        from types import GeneratorType
        if isinstance(iterator, GeneratorType):
            with _generators_lock:
                if iterator in _generators:
                    raise ValueError("Work factory reused a generator")
                _generators.add(iterator)
        self._iterator = iterator

    def _resume(self):
        start = self._clock()
        try:
            self._prepare()
            while True:
                self._check_bounds()
                with flow._activate(self._flow_context):
                    yielded = next(self._iterator)
                if yielded is not None:
                    _condition(yielded)
                    self._wait = yielded
                    return Work_State.Waiting
                if self._clock() - start >= self._slice_seconds:
                    return Work_State.Ready
        except StopIteration as finished:
            self._result = finished.value
            return Work_State.Completed
        except flow._Panic as panic:
            if panic.context is not self._flow_context:
                raise
            self._failure = panic.cause
            return Work_State.Failed
        except flow._Halt as halt:
            if halt.context is not self._flow_context:
                raise
            self._failure = flow.HaltedExecution("Work halted")
            return Work_State.Failed
        except Exception as error:
            self._failure = error
            if isinstance(error, TimeoutError):
                self._at_bound_failure()
            return Work_State.Failed

    def _at_bound_failure(self):
        close = getattr(self._iterator, "close", None)
        if close is not None:
            try:
                with flow._activate(self._flow_context):
                    close()
            except Exception as error:
                self._failure = error


class Scheduler:
    """Owns admission, claims, resource exclusion and observation."""
    def __init__(self, clock=monotonic, wall_clock=lambda: datetime.now(timezone.utc), *, preserve_resource_order=None):
        self._id = _new_identifier()
        self._clock = clock
        self._preserve_resource_order = (PRESERVE_RESOURCE_ORDER if preserve_resource_order is None
                                         else preserve_resource_order)
        self._wall_clock = wall_clock
        self._lock = RLock()
        self._work = {}
        self._workers = {}
        self._busy = {}
        self._keys = {}
        self._states = {state: [] for state in Work_State.ALL}
        self._worker_states = {state: [] for state in ("Idle", "Busy", "Unavailable", "Quarantined")}
        self._worker_state = {}
        self._worker_order = {}
        self._registration = 0
        self._revision = 0
        self._worker_revision = 0
        self._sequence = 0
        self._closed = False
        self._histories = {}
        self._registrations = {}
        self._retained = {}
        self._coordinator = None
        self._driving = set()
        self._wake_event = Event()

    def GetSchedulerIdentifier(self):
        return self._id

    def RegisterWorker(self, worker):
        with self._lock:
            self._open()
            identity = worker.GetWorkerIdentifier()
            if identity in self._workers:
                raise ValueError("Worker is already registered")
            state = worker.GetWorkerState()
            if state not in ("Idle", "Unavailable"):
                raise ValueError("Worker must be idle or unavailable at registration")
            worker._bind(self)
            self._workers[identity] = worker
            self._registration += 1
            self._worker_order[identity] = self._registration
            self._worker_state[identity] = state
            insort(self._worker_states[state], (self._registration, identity))
            self._worker_revision += 1
            pending = any(r["state"] not in TERMINAL for r in self._work.values())
        self._wake_event.set()
        if pending:
            self._notify()

    def UnregisterWorker(self, worker_id):
        with self._lock:
            worker = self._workers[worker_id]
            if worker_id in self._busy or self._worker_state[worker_id] not in ("Idle", "Unavailable"):
                raise ValueError("Worker has a live or uncertain assignment")
            alternatives = [w for i, w in self._workers.items() if i != worker_id
                            and self._worker_state[i] not in ("Quarantined", "Unavailable")]
            for record in self._work.values():
                if record["state"] not in TERMINAL and not any(
                        self._compatible(record["unit"], w) for w in alternatives):
                    raise ValueError("Worker is the last compatible resource for registered work")
            worker._unbind(self)
            self._remove_index(self._worker_states[self._worker_state[worker_id]], (self._worker_order[worker_id], worker_id))
            del self._workers[worker_id]
            del self._worker_order[worker_id]
            del self._worker_state[worker_id]
            self._worker_revision += 1

    @staticmethod
    def _remove_index(index, entry):
        position = bisect_left(index, entry)
        if position == len(index) or index[position] != entry:
            raise RuntimeError("State index is inconsistent")
        index.pop(position)

    def _worker_transition(self, identity, state):
        previous = self._worker_state[identity]
        if previous == state:
            return
        entry = (self._worker_order[identity], identity)
        self._remove_index(self._worker_states[previous], entry)
        insort(self._worker_states[state], entry)
        self._worker_state[identity] = state
        self._workers[identity]._set_state(state)
        self._worker_revision += 1

    def _open(self):
        if self._closed:
            raise ValueError("Scheduler is closed")

    @staticmethod
    def _compatible(unit, worker):
        try:
            worker.ValidateWork(unit)
            return True
        except Exception:
            return False

    def RegisterWork(self, unit):
        if not isinstance(unit, Work_Unit):
            raise TypeError("A Work_Unit is required")
        with self._lock, unit._lock:
            self._open()
            identity = unit.GetWorkUnitIdentifier()
            if identity in self._work or unit._owner is not None or unit._state in TERMINAL:
                raise ValueError("Work is already owned or has ended")
            if identity in self._retained and self._retained[identity] is not unit:
                raise ValueError("Work identity is already retained")
            deadline, _ = unit.Get__Deadline()
            timeout, _ = unit.Get__Timeout()
            minimum = unit.GetMinimumProcessingTime()
            exclusive_id, _ = unit.Get__ExclusiveResourceIdentifier()
            exclusive_id = _identifier_value(exclusive_id)
            if deadline is not None and (not isinstance(deadline, datetime) or deadline.utcoffset() is None):
                raise ValueError("Deadline must be timezone aware")
            if timeout is not None and (not isinstance(timeout, timedelta) or timeout < timedelta(0)):
                raise ValueError("Timeout must be a nonnegative duration")
            if not isinstance(minimum, timedelta) or minimum < timedelta(0) or minimum.total_seconds() > MAX_TIME_SLICE:
                raise ValueError("Minimum processing time exceeds the configured budget or is invalid")
            if not any(self._worker_state[i] not in ("Quarantined", "Unavailable") and self._compatible(unit, w)
                       for i, w in self._workers.items()):
                raise ValueError("No registered worker can honor the work requirements")
            state = Work_State.Waiting if unit._wait is not None else Work_State.Ready
            self._registration += 1
            self._sequence += 1
            record = dict(unit=unit, state=Work_State.Ready, exclusive_id=exclusive_id,
                worker=None, claim=None, deadline=deadline, timeout=timeout,
                minimum=minimum.total_seconds(), weight=unit.GetWeight(), started=unit._started, sequence=self._sequence, order=self._sequence,
                registration=self._registration,
                generation=unit._generation + 1, registered_at=self._wall_clock(),
                history=self._histories.setdefault(identity, []), deferred=False,
                condition=unit._wait, wait_generation=0)
            unit._owner = self
            unit._generation += 1
            self._work[identity] = record
            self._retained[identity] = unit
            self._registrations.setdefault(identity, []).append(
                Scheduler_Work_Unit(_new_identifier(), self._id, identity, record["registered_at"]))
            insort(self._states[Work_State.Ready], (record["registration"], identity))
            self._transition(record, state)
        self._notify(record)
        return identity

    def UnregisterWork(self, identity):
        with self._lock:
            record = self._work[identity]
            if record["state"] not in (Work_State.Ready, Work_State.Waiting) or record["claim"] is not None:
                raise ValueError("Work cannot be unregistered while active or terminal")
            unit = record["unit"]
            with unit._lock:
                self._remove_index(self._states[record["state"]], (record["registration"], identity))
                unit._owner = None
                unit._generation += 1
                unit._state = Work_State.Ready
                self._end_registration(identity, record["state"])
                del self._work[identity]
                self._revision += 1

    def _end_registration(self, identity, state):
        records = self._registrations.get(identity)
        if records and records[-1].ended is None:
            records[-1] = replace(records[-1], ended=self._wall_clock(), end_state=state)

    def _transition(self, record, state):
        identity = record["unit"].GetWorkUnitIdentifier()
        entry = (record["registration"], identity)
        self._remove_index(self._states[record["state"]], entry)
        insort(self._states[state], entry)
        record["state"] = state
        if state in (Work_State.Waiting, Work_State.InFlight):
            record["wait_generation"] += 1
        record["unit"]._set_state(state)
        if state in (Work_State.Completed, Work_State.Cancelled, Work_State.Failed):
            self._end_registration(identity, state)
        if state == Work_State.Indeterminate and record["worker"] is not None:
            self._worker_transition(record["worker"], "Quarantined")
        self._revision += 1

    def _release(self, record, outcome):
        worker_id = record["worker"]
        claim = record["claim"]
        if claim is not None:
            with claim.lock:
                claim.active = False
        if record["history"] and record["history"][-1].ended is None:
            record["history"][-1] = replace(record["history"][-1], ended=self._wall_clock(), outcome=outcome)
        if worker_id is not None:
            self._busy.pop(worker_id, None)
            try:
                available = self._workers[worker_id].GetWorkerState()
            except Exception:
                available = "Unavailable"
            self._worker_transition(worker_id, "Idle" if available in ("Busy", "Idle") else
                                    "Quarantined" if available == "Quarantined" else "Unavailable")
        key = record["exclusive_id"]
        if key is not None:
            self._keys.pop(key, None)
        record.update(worker=None, claim=None)

    def _refresh(self):
        """Probe outside the scheduler lock and revalidate the exact wait."""
        with self._lock:
            workers = [(i, w, self._worker_state[i], self._worker_revision) for i, w in self._workers.items()
                       if self._worker_state[i] in ("Idle", "Unavailable")]
            waits = [(i, r, r["state"], r["wait_generation"], r["condition"], r["claim"])
                     for i, r in self._work.items()
                     if r["state"] in (Work_State.Waiting, Work_State.InFlight)]
        for identity, worker, previous, revision in workers:
            try:
                state = worker.GetWorkerState()
            except Exception:
                state = "Quarantined"
            if state not in ("Idle", "Unavailable"):
                # Unclaimed access cannot be treated as available capacity.
                state = "Quarantined"
            with self._lock:
                if (self._workers.get(identity) is worker and self._worker_state[identity] == previous
                        and self._worker_revision == revision):
                    self._worker_transition(identity, state)
        for identity, record, state, generation, condition, claim in waits:
            error = None
            try:
                remaining = record["unit"]._remaining()
                expired = state == Work_State.Waiting and remaining is not None and remaining <= 0
                ready = expired or _ready(condition)
            except Exception as failure:
                error, ready = failure, False
            with self._lock:
                if (self._work.get(identity) is not record or record["state"] != state
                        or record["wait_generation"] != generation or record["condition"] is not condition
                        or record["claim"] is not claim):
                    continue
                if error is not None and state == Work_State.InFlight:
                    record["unit"]._failure = error
                    self._transition(record, Work_State.Indeterminate)
                    continue
                if not ready and error is None:
                    continue
                if state == Work_State.InFlight:
                    self._release(record, Work_State.Ready)
                unit = record["unit"]
                if error is not None:
                    unit._dependency_error = error
                unit._wait = record["condition"] = None
                self._transition(record, Work_State.Ready)

    def _reject_dependency(self, record):
        record["unit"]._dependency_error = ValueError("Work dependency would create a scheduling cycle")

    def _dependency_cycle(self, origin):
        wait = origin["unit"]._wait
        if not isinstance(wait, Work_Unit_Wait):
            return False
        target = wait.GetDependencyWorkUnitIdentifier()
        origin_id = origin["unit"].GetWorkUnitIdentifier()
        visited = set()
        pending = [target]
        while pending:
            identity = pending.pop()
            if identity == origin_id:
                return True
            if identity in visited or identity not in self._work:
                continue
            visited.add(identity)
            record = self._work[identity]
            if record["state"] in TERMINAL:
                continue
            condition = record["unit"]._wait
            if record["state"] == Work_State.Waiting and isinstance(condition, Work_Unit_Wait):
                pending.append(condition.GetDependencyWorkUnitIdentifier())
            key = record["exclusive_id"]
            if self._preserve_resource_order and key is not None:
                pending.extend(r["unit"].GetWorkUnitIdentifier() for r in self._work.values()
                    if r["exclusive_id"] == key and r["order"] < record["order"]
                    and r["state"] not in TERMINAL)
        return False

    def _eligible(self, record, worker):
        if not self._compatible(record["unit"], worker):
            return False
        key = record["exclusive_id"]
        if key is None:
            return True
        if key in self._keys:
            return False
        if self._preserve_resource_order:
            for earlier in self._work.values():
                if (earlier["order"] < record["order"]
                        and earlier["exclusive_id"] == key and earlier["state"] not in TERMINAL):
                    return False
        return True

    def _notify(self, record=None):
        self._wake_event.set()
        with self._lock:
            if self._coordinator is None:
                self._coordinator = Thread(target=self._coordinate, daemon=True)
                self._coordinator.start()

    def _coordinate(self):
        failed = False
        try:
            while True:
                try:
                    self._refresh()
                    with self._lock:
                        if not any(r["state"] not in TERMINAL for r in self._work.values()):
                            if self._coordinator is current_thread():
                                self._coordinator = None
                            return
                        for identity, worker in self._workers.items():
                            if self._worker_state[identity] != "Idle" or identity in self._driving:
                                continue
                            if any(r["state"] == Work_State.Ready and self._eligible(r, worker)
                                   for r in self._work.values()):
                                self._driving.add(identity)
                                try:
                                    Thread(target=self._drive_worker, args=(worker,), daemon=True).start()
                                except Exception:
                                    self._driving.discard(identity)
                                    raise
                    failed = False
                    self._wake_event.wait(0.01)
                    self._wake_event.clear()
                except Exception:
                    if not failed:
                        logging.exception("Scheduler coordinator will retry")
                    failed = True
                    self._wake_event.wait(0.1)
                    self._wake_event.clear()
        finally:
            with self._lock:
                if self._coordinator is current_thread():
                    self._coordinator = None

    def _drive_worker(self, worker):
        try:
            self._dispatch(worker)
        except Exception:
            # The claim is quarantined by _dispatch if resource access is uncertain.
            pass
        finally:
            with self._lock:
                self._driving.discard(worker.GetWorkerIdentifier())
                self._wake_event.set()

    def _dispatch(self, worker):
        worker_id = worker.GetWorkerIdentifier()
        self._refresh()
        with self._lock:
            if self._workers.get(worker_id) is not worker:
                return False
            if self._worker_state[worker_id] != "Idle" or worker.GetWorkerState() != "Idle":
                return False
            candidates = [r for r in self._work.values()
                          if r["state"] == Work_State.Ready and self._eligible(r, worker)]
            if SELECTION_POLICY == "weight":
                candidates.sort(key=lambda r: (r["deferred"], -r["weight"], r["sequence"]))
            elif SELECTION_POLICY == "arrival":
                candidates.sort(key=lambda r: (r["deferred"], r["sequence"]))
            else:
                raise ValueError("Unknown compiled scheduler selection policy")
            if not candidates:
                return False
            record = candidates[0]
            unit = record["unit"]
            if record["started"] is None:
                unit._bounds_clock = self._clock
                unit._wall_clock = self._wall_clock
                unit._started = record["started"] = self._clock()
            unit._slice_seconds = MAX_TIME_SLICE
            claim = _Dispatch(unit, worker)
            with unit._lock:
                unit._wait = None
            record.update(worker=worker_id, claim=claim)
            record["history"].append(Work_Unit_Worker(_new_identifier(), unit.GetWorkUnitIdentifier(), worker_id, self._wall_clock()))
            self._busy[worker_id] = unit.GetWorkUnitIdentifier()
            self._worker_transition(worker_id, "Busy")
            if record["exclusive_id"] is not None:
                self._keys[record["exclusive_id"]] = unit.GetWorkUnitIdentifier()
            self._transition(record, Work_State.Running)
        try:
            token = _execution.set(claim)
            try:
                state = worker.Dispatch(unit)
            finally:
                _execution.reset(token)
            condition = _condition(unit.GetWaitCondition()) if state in (
                Work_State.Waiting, Work_State.InFlight) else None
            with self._lock:
                if not claim.worker_used or not claim.work_used or claim.result != state:
                    raise ValueError("Worker did not relay the current work result")
                if state == Work_State.Indeterminate:
                    self._transition(record, Work_State.Indeterminate)
                    return True
                if state not in (Work_State.Ready, Work_State.Waiting, Work_State.InFlight,
                                 Work_State.Completed, Work_State.Cancelled, Work_State.Failed):
                    raise ValueError("Worker returned an invalid state")
                if state in (Work_State.Waiting, Work_State.InFlight):
                    record["condition"] = condition
                if state == Work_State.InFlight:
                    unit._flight_conditions = [r for r in unit._flight_conditions if r() is not None]
                    if any(condition is r() for r in unit._flight_conditions):
                        raise ValueError("An in-flight condition cannot be reused")
                    try:
                        unit._flight_conditions.append(ref(condition))
                    except TypeError:
                        # Non-weak-referenceable conditions still require producer-side proof.
                        pass
                    self._transition(record, Work_State.InFlight)
                    return True
                if state == Work_State.Waiting:
                    if self._dependency_cycle(record):
                        self._reject_dependency(record)
                        state = Work_State.Ready
                self._release(record, state)
                if state == Work_State.Ready:
                    self._sequence += 1
                    record["sequence"] = self._sequence
                    record["deferred"] = UNFINISHED_QUEUE_POLICY == "deferred"
                self._transition(record, state)
            return True
        except BaseException:
            with self._lock:
                self._transition(record, Work_State.Indeterminate)
            raise

    def _read_work(self, identity):
        with self._lock:
            record = self._work[identity]
            return identity, record["state"], record["weight"]

    def _read_worker(self, identity):
        with self._lock:
            return identity, self._worker_state[identity]

    def _forget(self, identity):
        """Release retained history after the owner's retention policy permits it."""
        with self._lock:
            record = self._work[identity]
            if record["state"] not in (Work_State.Completed, Work_State.Cancelled, Work_State.Failed):
                raise ValueError("Only confirmed terminal work can be forgotten")
            self._remove_index(self._states[record["state"]], (record["registration"], identity))
            del self._work[identity]
            self._retained.pop(identity, None)
            self._registrations.pop(identity, None)
            self._histories.pop(identity, None)
            self._revision += 1

    def _page(self, kind, state, limit, cursor, revision, ids):
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 256:
            raise ValueError("Page limit must be between 1 and 256")
        offset = 0
        if cursor is not None:
            if not isinstance(cursor, tuple) or len(cursor) != 5 or cursor[:4] != (self._id, kind, state, revision):
                raise ValueError("Cursor is stale or belongs to another query")
            last = cursor[4]
            if isinstance(last, bool) or not isinstance(last, int) or last < 0:
                raise ValueError("Invalid cursor position")
            offset = bisect_left(ids, (last + 1,))
        end = min(offset + limit, len(ids))
        following = (self._id, kind, state, revision, ids[end - 1][0]) if end < len(ids) else None
        return _Page(tuple(identity for _, identity in ids[offset:end]), following)

    def _list_work_units_by_state(self, state, limit, cursor=None):
        with self._lock:
            if not isinstance(state, Work_State):
                raise TypeError("A work state is required")
            return self._page("work", state, limit, cursor, self._revision, self._states[state])

    def _list_workers_by_state(self, state, limit, cursor=None):
        with self._lock:
            if state not in self._worker_states:
                raise ValueError("Unknown worker state")
            return self._page("worker", state, limit, cursor, self._worker_revision, self._worker_states[state])

    def Close(self):
        """Stop admission. Existing work retains its resources until it releases them."""
        with self._lock:
            self._closed = True
            self._wake_event.set()


class Caller_Scheduler(Scheduler):
    """Scheduler adapter that dispatches an explicitly placed call on its caller."""
    def _notify(self, record=None):
        if record is None:
            return
        worker_id, _ = record["unit"].Get__RequiredWorkerIdentifier()
        with self._lock:
            worker = self._workers[worker_id]
        if not self._dispatch(worker):
            raise ValueError("Caller work cannot be dispatched immediately")
