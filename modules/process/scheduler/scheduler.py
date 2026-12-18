# For license and copyright information please see the LEGAL file in the code repository
"""Cooperative realization of the Process Scheduler contracts."""
from dataclasses import dataclass, replace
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
    HIGHER_WEIGHT_DISPATCH_BURST, MAX_TIME_SLICE, UNFINISHED_QUEUE_POLICY,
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
class Work_Unit_State:
    phase: str


for _phase in ("Ready", "Running", "Waiting", "InFlight", "Completed",
               "Cancelled", "Failed", "Indeterminate"):
    setattr(Work_Unit_State, _phase, Work_Unit_State(_phase))
Work_Unit_State.ALL = tuple(getattr(Work_Unit_State, phase) for phase in (
    "Ready", "Running", "Waiting", "InFlight", "Completed", "Cancelled", "Failed", "Indeterminate"))


TERMINAL = {Work_Unit_State.Completed, Work_Unit_State.Cancelled, Work_Unit_State.Failed, Work_Unit_State.Indeterminate}


def _identifier_value(value):
    """Accept canonical immutable identifier values in this Python adapter."""
    if value is None or type(value) in (int, str, bytes):
        return value
    if type(value) is tuple:
        return tuple(_identifier_value(part) for part in value)
    raise TypeError("Identifiers must be canonical immutable values")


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

    def finish_work(self, error):
        with self.lock:
            self.result = error


class _Work_Assignment:
    """Work can request a wake. Only the worker can confirm device release."""
    def __init__(self, assigner):
        self._assigner = assigner
        self._lock = RLock()
        self._state = None
        self._pending = False

    def Assign__Work_Unit_State(self, state):
        if state != Work_Unit_State.Ready:
            raise ValueError("Only readiness may be assigned")
        with self._lock:
            if self._state is None:
                if self._pending:
                    raise ValueError("Assignment was already received")
                self._pending = True
                return
            if self._state not in (Work_Unit_State.Waiting, Work_Unit_State.InFlight):
                raise ValueError("Work has no waiting or in-flight assignment")
            self._state = Work_Unit_State.Ready
        self._assigner.Assign__Work_Unit_State(state)

    def _bind(self, state):
        with self._lock:
            self._state = state
            pending = self._pending and state in (Work_Unit_State.Waiting, Work_Unit_State.InFlight)
            if pending:
                self._state = Work_Unit_State.Ready
        if pending:
            self._assigner.Assign__Work_Unit_State(Work_Unit_State.Ready)


class _Scheduler_Work_Unit_State_Assignment:
    """Private capability scoped to one dispatch."""
    def __init__(self, scheduler, record):
        self.scheduler, self.record = scheduler, record
        self.notified = False

    def Assign__Work_Unit_State(self, state):
        if state != Work_Unit_State.Ready:
            raise ValueError("Only readiness may be assigned")
        self.scheduler._assign_ready(self)


class Assigner_Work_Unit_State:
    """State changes owned by the Work_Unit and reconciled with its Scheduler."""
    def Assign__Work_Unit_State(self, state):
        assigner = getattr(self, "_assigner", None)
        if assigner is not None and state == Work_Unit_State.Ready:
            return assigner.Assign__Work_Unit_State(state)
        return self._assign_work_unit_state(state)


class Work_Unit(Assigner_Work_Unit_State):
    """One invocation. Its continuation and result remain with the unit."""
    def __init__(self, weight, *, deadline=None, timeout=None, minimum=None, identifier=None, worker_identifier=None):
        self._id = _new_identifier() if identifier is None else identifier
        _identifier_value(self._id)
        self._worker_identifier = worker_identifier
        _identifier_value(self._worker_identifier)
        self._weight = checked_weight(weight)
        self._deadline, self._timeout = deadline, timeout
        self._minimum = timedelta(0) if minimum is None else minimum
        self._lock = RLock()
        self._owner = None
        self._generation = 0
        self._started = None
        self._bounds_clock = monotonic
        self._wall_clock = lambda: datetime.now(timezone.utc)
        self._slice_seconds = MAX_TIME_SLICE
        self._state = Work_Unit_State.Ready
        self._failure = self._result = self._dependency_error = None
        self._assigner = None

    def GetWorkUnitIdentifier(self):
        return self._id

    def GetWeight(self):
        return self._weight

    def Get__MinimumProcessingTime(self):
        return self._minimum

    def Get__Worker_Identifier(self):
        return self._worker_identifier

    def Get__Deadline(self):
        return self._deadline, self._deadline is not None

    def Get__Timeout(self):
        return self._timeout, self._timeout is not None

    def GetWorkUnitState(self):
        with self._lock:
            return self._state

    def GetResult(self):
        with self._lock:
            if self._state != Work_Unit_State.Completed:
                raise ValueError("Work has not completed")
            return self._result

    def _set_state(self, state):
        with self._lock:
            self._state = state

    def _assign_work_unit_state(self, state):
        if state not in (Work_Unit_State.Ready, Work_Unit_State.Cancelled):
            raise ValueError("Only readiness or queued cancellation may be assigned")
        with self._lock:
            previous = self._state
            allowed = (previous == Work_Unit_State.Waiting and state in
                       (Work_Unit_State.Ready, Work_Unit_State.Cancelled))
            allowed = allowed or (previous == Work_Unit_State.Ready and state == Work_Unit_State.Cancelled)
            allowed = allowed or (previous == Work_Unit_State.InFlight and state == Work_Unit_State.Ready)
            if not allowed:
                raise ValueError("Work state cannot be assigned from its current phase")
            owner = self._owner
            if owner is None:
                raise ValueError("Work has no registered Scheduler")
            self._state = state
        try:
            owner.UpdateWork(self)
        except Exception:
            with self._lock:
                if self._state == state:
                    self._state = previous
            raise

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

    def Execute(self, worker):
        authority = _execution.get()
        if authority is None or authority.worker is not worker or authority.unit is not self:
            raise ValueError("Work has no current execution authority")
        with self._lock:
            if self._state != Work_Unit_State.Running:
                raise ValueError("Work is not running")
            authority.enter_work(self)
        try:
            if self._dependency_error is not None:
                raise self._dependency_error
            self._check_bounds(minimum=True)
        except Exception as error:
            self._failure = error
            self._at_bound_failure()
            state = Work_Unit_State.Failed
        else:
            self._assigner = authority.work_assigner
            state = self._resume()
        error = self._failure if state in (Work_Unit_State.Failed, Work_Unit_State.Indeterminate) else None
        self._set_state(state)
        if self._owner is not None:
            self._owner.UpdateWork(self)
        authority.finish_work(error)
        return error

    def _at_bound_failure(self):
        pass

    def _resume(self):
        raise NotImplementedError


class Cooperative_Worker:
    """A logical slot that executes supported work at cooperative safe points."""
    def __init__(self, worker_id=None):
        self._id = _new_identifier() if worker_id is None else worker_id
        _identifier_value(self._id)
        self._lock = RLock()
        self._owner = None
        self._state = "Idle"

    def GetWorkerIdentifier(self):
        return self._id

    def GetWorkerState(self):
        with self._lock:
            return self._state

    def _supports_work(self, unit):
        return isinstance(unit, Work_Unit)

    def ValidateWork(self, unit):
        if not self._supports_work(unit):
            raise ValueError("Worker cannot execute the work")

    def Dispatch(self, unit):
        authority = _execution.get()
        if authority is None:
            raise ValueError("Worker has no current execution authority")
        authority.enter_worker(self, unit)
        work_assigner = _Work_Assignment(authority.assigner)
        authority.work_assigner = work_assigner
        unit._assigner = work_assigner
        try:
            error = unit.Execute(self)
        except BaseException:
            work_assigner._bind(Work_Unit_State.Indeterminate)
            unit._assigner = None
            raise
        state = unit.GetWorkUnitState()
        work_assigner._bind(state)
        unit._assigner = work_assigner if state in (Work_Unit_State.Waiting, Work_Unit_State.InFlight) else None
        return error

    def _bind(self, owner):
        with self._lock:
            if self._owner is not None:
                raise ValueError("Worker belongs to another scheduler")
            self._owner = owner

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
                    if not callable(yielded):
                        raise TypeError("Yield a subscription function or None")
                    yielded(self)
                    return Work_Unit_State.Waiting
                if self._clock() - start >= self._slice_seconds:
                    return Work_Unit_State.Ready
        except StopIteration as finished:
            self._result = finished.value
            return Work_Unit_State.Completed
        except flow._Panic as panic:
            if panic.context is not self._flow_context:
                raise
            self._failure = panic.cause
            return Work_Unit_State.Failed
        except flow._Halt as halt:
            if halt.context is not self._flow_context:
                raise
            self._failure = flow.HaltedExecution("Work halted")
            return Work_Unit_State.Failed
        except Exception as error:
            self._failure = error
            if isinstance(error, TimeoutError):
                self._at_bound_failure()
            return Work_Unit_State.Failed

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
    def __init__(self, clock=monotonic, wall_clock=lambda: datetime.now(timezone.utc)):
        if (isinstance(HIGHER_WEIGHT_DISPATCH_BURST, bool)
                or not isinstance(HIGHER_WEIGHT_DISPATCH_BURST, int)
                or HIGHER_WEIGHT_DISPATCH_BURST < 1):
            raise ValueError("Higher-weight dispatch burst must be a positive integer")
        self._id = _new_identifier()
        self._clock = clock
        self._wall_clock = wall_clock
        self._lock = RLock()
        self._work = {}
        self._workers = {}
        self._busy = {}
        self._states = {state: [] for state in Work_Unit_State.ALL}
        self._worker_states = {state: [] for state in ("Idle", "Busy", "Unavailable", "Quarantined", "Retired")}
        self._worker_state = {}
        self._worker_order = {}
        self._registration = 0
        self._revision = 0
        self._worker_revision = 0
        self._sequence = 0
        self._weight_service = {}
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

    def UpdateWorker(self, worker):
        with self._lock:
            identity = worker.GetWorkerIdentifier()
            if self._workers.get(identity) is not worker or worker._owner is not self:
                raise ValueError("Worker is not registered with this Scheduler")
            state = worker.GetWorkerState()
            if state not in self._worker_states:
                raise ValueError("Worker reported an unsupported state")
            if identity in self._busy:
                active = self._work.get(self._busy[identity])
                if state == "Idle" and active is not None and active["state"] == Work_Unit_State.InFlight:
                    active["release_confirmed"] = True
                    assigner = active["assigner"]
                    if assigner is not None and assigner.notified:
                        self._apply_ready(active)
                    return
                raise ValueError("Worker cannot change lifecycle state while it has a live assignment")
            if state == "Busy":
                state = "Quarantined"
            previous = self._worker_state[identity]
            self._worker_transition(identity, state)
            if self._worker_state[identity] == previous:
                self._worker_revision += 1
            runnable = state == "Idle" and any(r["state"] == Work_Unit_State.Ready
                                                for r in self._work.values())
        if runnable:
            self._notify()

    @staticmethod
    def _remove_index(index, entry):
        position = bisect_left(index, entry)
        if position == len(index) or index[position] != entry:
            raise RuntimeError("State index is inconsistent")
        index.pop(position)

    def _worker_transition(self, identity, state):
        previous = self._worker_state[identity]
        if previous == "Retired" and state != "Retired":
            raise ValueError("A retired worker cannot return to scheduling")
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
            worker_identifier = unit.Get__Worker_Identifier()
            if worker_identifier is not None and worker_identifier != worker.GetWorkerIdentifier():
                return False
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
            minimum = unit.Get__MinimumProcessingTime()
            if deadline is not None and (not isinstance(deadline, datetime) or deadline.utcoffset() is None):
                raise ValueError("Deadline must be timezone aware")
            if timeout is not None and (not isinstance(timeout, timedelta) or timeout < timedelta(0)):
                raise ValueError("Timeout must be a nonnegative duration")
            if not isinstance(minimum, timedelta) or minimum < timedelta(0) or minimum.total_seconds() > MAX_TIME_SLICE:
                raise ValueError("Minimum processing time exceeds the configured budget or is invalid")
            if not any(self._worker_state[i] not in ("Quarantined", "Unavailable", "Retired") and self._compatible(unit, w)
                       for i, w in self._workers.items()):
                raise ValueError("No registered worker can honor the work requirements")
            self._registration += 1
            self._sequence += 1
            record = dict(unit=unit, state=Work_Unit_State.Ready,
                worker=None, claim=None, deadline=deadline, timeout=timeout,
                minimum=minimum.total_seconds(), weight=unit.GetWeight(), started=unit._started, sequence=self._sequence, order=self._sequence,
                registration=self._registration,
                generation=unit._generation + 1, registered_at=self._wall_clock(),
                history=self._histories.setdefault(identity, []), deferred=False,
                assigner=None, release_confirmed=False)
            unit._owner = self
            unit._generation += 1
            self._work[identity] = record
            self._retained[identity] = unit
            self._registrations.setdefault(identity, []).append(
                Scheduler_Work_Unit(_new_identifier(), self._id, identity, record["registered_at"]))
            insort(self._states[Work_Unit_State.Ready], (record["registration"], identity))
        self._notify(record)

    def UpdateWork(self, unit):
        with self._lock:
            identity = unit.GetWorkUnitIdentifier()
            record = self._work.get(identity)
            if record is None or record["unit"] is not unit or unit._owner is not self:
                raise ValueError("Work is not registered with this Scheduler")
            with unit._lock:
                previous, state = record["state"], unit._state
            if previous == state:
                self._revision += 1
                return
            if previous == Work_Unit_State.Running:
                if state not in (Work_Unit_State.Ready, Work_Unit_State.Waiting, Work_Unit_State.InFlight,
                                 Work_Unit_State.Completed, Work_Unit_State.Cancelled, Work_Unit_State.Failed,
                                 Work_Unit_State.Indeterminate):
                    raise ValueError("Work reported an invalid execution outcome")
                self._revision += 1
                return
            if previous == Work_Unit_State.Ready and state == Work_Unit_State.Cancelled:
                record["assigner"] = None
                self._transition(record, state)
            elif previous == Work_Unit_State.Waiting and state in (Work_Unit_State.Ready, Work_Unit_State.Cancelled):
                record["assigner"] = None
                self._transition(record, state)
            elif previous == Work_Unit_State.InFlight and state == Work_Unit_State.Ready:
                worker_id, claim = record["worker"], record["claim"]
                worker = self._workers.get(worker_id)
                if (worker is None or claim is None or not claim.active
                        or not record.get("release_confirmed") or worker.GetWorkerState() != "Idle"):
                    raise ValueError("The InFlight worker has not confirmed release")
                self._release(record, state)
                self._transition(record, state)
            else:
                raise ValueError("Work state change is not valid for its registered phase")
        self._notify(record if state == Work_Unit_State.Ready else None)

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
        record["unit"]._set_state(state)
        if state in (Work_Unit_State.Completed, Work_Unit_State.Cancelled, Work_Unit_State.Failed):
            self._end_registration(identity, state)
        if state == Work_Unit_State.Indeterminate and record["worker"] is not None:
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
            self._worker_transition(worker_id, "Retired" if available == "Retired" else
                                    "Idle" if available in ("Busy", "Idle") else
                                    "Quarantined" if available == "Quarantined" else "Unavailable")
        record.update(worker=None, claim=None)

    def _refresh(self):
        """Probe outside the scheduler lock and revalidate the exact wait."""
        with self._lock:
            workers = [(i, w, self._worker_state[i], self._worker_revision) for i, w in self._workers.items()
                       if self._worker_state[i] in ("Idle", "Unavailable")]
        for identity, worker, previous, revision in workers:
            try:
                state = worker.GetWorkerState()
            except Exception:
                state = "Quarantined"
            if state not in ("Idle", "Unavailable", "Retired", "Quarantined"):
                # Unclaimed access cannot be treated as available capacity.
                state = "Quarantined"
            with self._lock:
                if (self._workers.get(identity) is worker and self._worker_state[identity] == previous
                        and self._worker_revision == revision):
                    self._worker_transition(identity, state)
        # Waiting work is notified by its owner. Only time bounds need a probe.
        with self._lock:
            for record in list(self._work.values()):
                if record["state"] != Work_Unit_State.Waiting:
                    continue
                remaining = record["unit"]._remaining()
                if remaining is not None and remaining <= 0:
                    record["assigner"] = None
                    record["unit"]._dependency_error = TimeoutError("Work time bound is insufficient")
                    self._transition(record, Work_Unit_State.Ready)

    def _assign_ready(self, assigner):
        with self._lock:
            record = assigner.record
            identity = record["unit"].GetWorkUnitIdentifier()
            if (self._work.get(identity) is not record or record["assigner"] is not assigner
                    or assigner.notified):
                raise ValueError("Assignment is stale or already received")
            if record["state"] not in (Work_Unit_State.Running, Work_Unit_State.Waiting, Work_Unit_State.InFlight):
                raise ValueError("Work cannot accept a readiness assignment")
            assigner.notified = True
            if record["state"] == Work_Unit_State.Running:
                return
            if record["state"] == Work_Unit_State.InFlight:
                worker = self._workers.get(record["worker"])
                if (worker is None or not record.get("release_confirmed")
                        or worker.GetWorkerState() != "Idle"):
                    return
            self._apply_ready(record)
        self._notify()

    def _apply_ready(self, record):
        record["assigner"] = None
        record["unit"]._set_state(Work_Unit_State.Ready)
        self.UpdateWork(record["unit"])

    def _eligible(self, record, worker):
        return self._compatible(record["unit"], worker)

    def _select_work(self, worker_id, candidates):
        # Unfinished work can have its own deferred set. Apply the same Weight
        # service rule to whichever set the configured policy selects first.
        deferred = candidates[0]["deferred"]
        active = [record for record in candidates if record["deferred"] == deferred]
        bands = {}
        for record in active:
            bands.setdefault(record["weight"], []).append(record)
        highest = max(bands)
        service = self._weight_service.setdefault(worker_id, {
            "deferred": deferred, "highest": highest,
            "highest_count": 0, "last_lower": highest,
        })
        if service["deferred"] != deferred:
            service.update(deferred=deferred, highest=highest,
                           highest_count=0, last_lower=highest)
        else:
            # Keep accumulated service when the highest active band changes.
            # Resetting here lets transient top bands starve continuously
            # eligible lower bands by repeatedly restarting the burst.
            service["highest"] = highest

        lower = sorted((weight for weight in bands if weight < highest), reverse=True)
        if not lower:
            selected_weight = highest
            service["highest_count"] = 0
            service["last_lower"] = highest
        elif service["highest_count"] >= HIGHER_WEIGHT_DISPATCH_BURST:
            previous = service["last_lower"]
            after_previous = [weight for weight in lower if weight < previous]
            selected_weight = max(after_previous) if after_previous else lower[0]
            service["last_lower"] = selected_weight
            service["highest_count"] = 0
        else:
            selected_weight = highest
            service["highest_count"] += 1

        # The sequence merges scheduler-wide and Worker-pinned lanes without
        # disturbing FIFO order inside either lane.
        return min(bands[selected_weight], key=lambda record: record["sequence"])

    def _notify(self, record=None):
        self._wake_event.set()
        with self._lock:
            if self._coordinator is None:
                self._coordinator = Thread(target=self._coordinate, daemon=True)
                self._coordinator.start()

    def _next_wait_timeout(self):
        with self._lock:
            deadlines = [record["unit"]._remaining()
                         for record in self._work.values()
                         if record["state"] == Work_Unit_State.Waiting]
        deadlines = [remaining for remaining in deadlines if remaining is not None]
        if not deadlines:
            return None
        return min(60.0, max(0.001, min(deadlines)))

    def _coordinate(self):
        failed = False
        try:
            while True:
                self._wake_event.clear()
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
                            if any(r["state"] == Work_Unit_State.Ready and self._eligible(r, worker)
                                   for r in self._work.values()):
                                self._driving.add(identity)
                                try:
                                    Thread(target=self._drive_worker, args=(worker,), daemon=True).start()
                                except Exception:
                                    self._driving.discard(identity)
                                    raise
                    failed = False
                    self._wake_event.wait(self._next_wait_timeout())
                except Exception:
                    if not failed:
                        logging.exception("Scheduler coordinator will retry")
                    failed = True
                    self._wake_event.wait(0.1)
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
                          if r["state"] == Work_Unit_State.Ready
                          and r["unit"].GetWorkUnitState() == Work_Unit_State.Ready
                          and self._eligible(r, worker)]
            candidates.sort(key=lambda r: (r["deferred"], r["sequence"]))
            if not candidates:
                return False
            record = self._select_work(worker_id, candidates)
            unit = record["unit"]
            if record["started"] is None:
                unit._bounds_clock = self._clock
                unit._wall_clock = self._wall_clock
                unit._started = record["started"] = self._clock()
            unit._slice_seconds = MAX_TIME_SLICE
            claim = _Dispatch(unit, worker)
            assigner = _Scheduler_Work_Unit_State_Assignment(self, record)
            claim.assigner = assigner
            record.update(worker=worker_id, claim=claim, assigner=assigner, release_confirmed=False)
            record["history"].append(Work_Unit_Worker(_new_identifier(), unit.GetWorkUnitIdentifier(), worker_id, self._wall_clock()))
            self._busy[worker_id] = unit.GetWorkUnitIdentifier()
            self._worker_transition(worker_id, "Busy")
            self._transition(record, Work_Unit_State.Running)
        try:
            token = _execution.set(claim)
            try:
                outcome = worker.Dispatch(unit)
            finally:
                _execution.reset(token)
            with self._lock:
                if not claim.worker_used or not claim.work_used or claim.result != outcome:
                    raise ValueError("Worker did not relay the current work result")
                state, error = unit.GetWorkUnitState(), outcome
                if state == Work_Unit_State.Indeterminate:
                    self._transition(record, Work_Unit_State.Indeterminate)
                    return True
                if state not in (Work_Unit_State.Ready, Work_Unit_State.Waiting, Work_Unit_State.InFlight,
                                 Work_Unit_State.Completed, Work_Unit_State.Cancelled, Work_Unit_State.Failed):
                    raise ValueError("Worker returned an invalid state")
                if state == Work_Unit_State.InFlight:
                    self._transition(record, state)
                    if assigner.notified and record.get("release_confirmed"):
                        self._apply_ready(record)
                    return True
                self._release(record, state)
                if state == Work_Unit_State.Ready:
                    self._sequence += 1
                    record["sequence"] = self._sequence
                    record["deferred"] = UNFINISHED_QUEUE_POLICY == "deferred"
                self._transition(record, state)
                if state == Work_Unit_State.Waiting and assigner.notified:
                    self._apply_ready(record)
                elif state != Work_Unit_State.Waiting:
                    record["assigner"] = None
            return True
        except BaseException:
            with self._lock:
                record["assigner"] = None
                self._transition(record, Work_Unit_State.Indeterminate)
            raise

    def _read_work(self, identity):
        with self._lock:
            record = self._work[identity]
            worker_identifier = record["unit"].Get__Worker_Identifier()
            return identity, record["state"], record["weight"], worker_identifier

    def _read_worker(self, identity):
        with self._lock:
            return identity, self._worker_state[identity]

    def _forget(self, identity):
        """Release retained history after the owner's retention policy permits it."""
        with self._lock:
            record = self._work[identity]
            if record["state"] not in (Work_Unit_State.Completed, Work_Unit_State.Cancelled, Work_Unit_State.Failed):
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
            if not isinstance(state, Work_Unit_State):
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


_caller_worker = ContextVar("scheduler_caller_worker", default=None)


class Caller_Scheduler(Scheduler):
    """Scheduler adapter that dispatches an explicitly placed call on its caller."""
    def _register_on_caller(self, unit, worker):
        token = _caller_worker.set(worker)
        try:
            return self.RegisterWork(unit)
        finally:
            _caller_worker.reset(token)

    def _notify(self, record=None):
        if record is None:
            return
        worker = _caller_worker.get()
        if worker is None or not self._dispatch(worker):
            raise ValueError("Caller work cannot be dispatched immediately")
