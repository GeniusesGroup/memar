# For license and copyright information please see the LEGAL file in the code repository
"""Cooperative realization of the Process Scheduler contracts."""
from dataclasses import dataclass, replace
from bisect import bisect_left, insort
from datetime import datetime, timedelta, timezone
from enum import Enum
from importlib import import_module
from threading import RLock, Thread, Event
from time import monotonic, time_ns
from weakref import WeakSet

from modules.process.scheduler.primitive.weight import checked_weight
from modules.process.scheduler.config.scheduler import MAX_TIME_SLICE, UNFINISHED_QUEUE_POLICY, SELECTION_POLICY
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


class Work_State(Enum):
    Unregistered = "Unregistered"
    Registered = "Registered"
    Ready = "Ready"
    Assigned = "Assigned"
    Running = "Running"
    Waiting = "Waiting"
    InFlight = "InFlight"
    Completed = "Completed"
    Cancelled = "Cancelled"
    Failed = "Failed"
    Indeterminate = "Indeterminate"


TERMINAL = {Work_State.Completed, Work_State.Cancelled, Work_State.Failed, Work_State.Indeterminate}


def _ready(condition):
    if not callable(getattr(condition, "IsReady", None)):
        raise TypeError("A latched wait condition is required")
    return condition.IsReady()


@dataclass(frozen=True)
class In_Flight:
    """The signal confirms that this assignment's device access has ended."""
    completion: object


@dataclass(frozen=True)
class Scheduling_Policy:
    key: object = None
    worker_id: object = None
    ordered: bool = False
    hardware_id: object = None

    def __post_init__(self):
        for value in (self.key, self.worker_id, self.hardware_id):
            if value is not None:
                hash(value)
        if self.ordered and self.key is None:
            raise ValueError("Ordering requires a scheduling key")

    def AllowsWorker(self, worker):
        return (self.worker_id is None or self.worker_id == worker.GetWorkerIdentifier()) and (
            self.hardware_id is None or worker.GetWorkerCapabilities().SupportsPlacement(self.hardware_id))


@dataclass(frozen=True)
class Work_Unit_Request:
    work_id: object
    request_id: object

    def GetWorkUnitIdentifier(self):
        return self.work_id

    def GetRequestIdentifier(self):
        return self.request_id


@dataclass(frozen=True)
class Worker_Hardware:
    worker_id: object
    hardware_id: object

    def GetWorkerIdentifier(self):
        return self.worker_id

    def GetHardwareIdentifier(self):
        return self.hardware_id


@dataclass(frozen=True)
class Work_Assignment_Record:
    work_id: object
    worker_id: object
    started: object
    ended: object = None
    outcome: object = None

    def GetWorkUnitIdentifier(self):
        return self.work_id

    def GetWorkerIdentifier(self):
        return self.worker_id

    def GetAssignmentStart(self):
        return self.started

    def GetAssignmentEnd(self):
        return self.ended, self.ended is not None

    def GetAssignmentOutcome(self):
        return self.outcome, self.outcome is not None


@dataclass(frozen=True)
class Work_Registration_Record:
    scheduler_id: object
    work_id: object
    started: object
    ended: object = None
    reason: object = None

    def GetSchedulerIdentifier(self):
        return self.scheduler_id

    def GetWorkUnitIdentifier(self):
        return self.work_id

    def GetRegistrationStart(self):
        return self.started

    def GetRegistrationEnd(self):
        return self.ended, self.ended is not None

    def GetRegistrationReason(self):
        return self.reason, self.reason is not None


@dataclass(frozen=True)
class Work_Snapshot:
    id: object
    state: Work_State
    worker_id: object
    cancellation_requested: bool
    weight: int
    request: object = None
    assignments: tuple = ()
    registered_at: object = None
    unregistered_at: object = None
    registrations: tuple = ()
    request_identifier: object = None

    def GetAssociatedRequestIdentifier(self):
        return self.request_identifier, self.request_identifier is not None

    def GetWorkUnitIdentifier(self):
        return self.id

    def GetWorkState(self):
        return self.state

    def GetWeight(self):
        return self.weight

    def GetAssignedWorkerIdentifier(self):
        return self.worker_id, self.worker_id is not None

    def GetWorkUnitRequest(self):
        return self.request, self.request is not None

    def GetWorkAssignmentRecords(self):
        return self.assignments

    def GetWorkRegistrationRecords(self):
        return self.registrations


@dataclass(frozen=True)
class Worker_Snapshot:
    id: object
    state: str
    work_id: object
    hardware: object = None
    hardware_identifier: object = None

    def GetAssociatedHardwareIdentifier(self):
        return self.hardware_identifier, self.hardware_identifier is not None

    def GetWorkerIdentifier(self):
        return self.id

    def GetWorkerState(self):
        return self.state

    def GetAssignedWorkUnitIdentifier(self):
        return self.work_id, self.work_id is not None

    def GetWorkerHardware(self):
        return self.hardware, self.hardware is not None


@dataclass(frozen=True)
class Page:
    ids: tuple
    cursor: object

    def GetNextCursor(self):
        return self.cursor, self.cursor is not None


class Work_Unit_Page(Page):
    def GetWorkUnitIdentifiers(self):
        return self.ids


class Worker_Page(Page):
    def GetWorkerIdentifiers(self):
        return self.ids


class Work_Unit:
    """One invocation. Its continuation and result remain with the unit."""
    def __init__(self, weight, *, policy=None, deadline=None, timeout=None, minimum=None,
                 identifier=None, request_identifier=None):
        self._id = _new_identifier() if identifier is None else identifier
        hash(self._id)
        self._weight = checked_weight(weight)
        self._policy = Scheduling_Policy() if policy is None else policy
        self._deadline = deadline
        self._timeout = timeout
        self._minimum = timedelta(0) if minimum is None else minimum
        self._request_identifier = request_identifier
        self._request = (None if request_identifier is None or request_identifier == self._id else
                         Work_Unit_Request(self._id, request_identifier))
        self._lock = RLock()
        self._owner = None
        self._generation = 0
        self._started = None
        self._bounds_clock = None
        self._assignment = None
        self._state = Work_State.Unregistered
        self._wait = None
        self._failure = None
        self._result = None

    def GetWorkUnitIdentifier(self):
        return self._id

    def GetWeight(self):
        return self._weight

    def GetSchedulingPolicy(self):
        return self._policy

    def GetMinimumProcessingTime(self):
        return self._minimum

    def GetDeadline(self):
        return self._deadline

    def GetTimeout(self):
        return self._timeout

    def ConfigureRequirements(self, policy, minimum=None, deadline=None, timeout=None, weight=None):
        """Change requirements only while no scheduler owns the continuation."""
        with self._lock:
            if self._owner is not None or self._state != Work_State.Unregistered:
                raise ValueError("Registered work requirements are immutable")
            if weight is not None:
                self._weight = checked_weight(weight)
            self._policy = policy
            self._minimum = timedelta(0) if minimum is None else minimum
            self._deadline = deadline
            self._timeout = timeout

    def GetWorkState(self):
        with self._lock:
            return self._state

    def GetWaitCondition(self):
        with self._lock:
            if self._state not in (Work_State.Waiting, Work_State.InFlight):
                raise ValueError("Work is not waiting")
            return self._wait

    def GetWorkFailure(self):
        with self._lock:
            return self._failure if self._state == Work_State.Failed else None

    def GetResult(self):
        with self._lock:
            if self._state != Work_State.Completed:
                raise ValueError("Work has not completed")
            return self._result

    def _set_state(self, state):
        with self._lock:
            self._state = state

    def Resume(self, assignment, worker_id):
        with self._lock:
            if self._assignment is not assignment or self._state != Work_State.Running:
                raise ValueError("Assignment is not active for this work")
            assignment.ConsumeAssignment(self.GetWorkUnitIdentifier(), worker_id)
        if assignment.IsCancellationRequested():
            return self._cancel(assignment, worker_id)
        return self._resume(assignment, worker_id)

    def _cancel(self, assignment, worker_id):
        return Work_State.Cancelled

    def _resume(self, assignment, worker_id):
        raise NotImplementedError


class Work_Assignment:
    """A single-use permission issued by the scheduler."""
    def __init__(self, unit, worker_id, time_slice=1.0, generation=None):
        self._unit = unit
        self._slice = time_slice
        self._generation = generation
        self._worker_id = worker_id
        self._used = False
        self._cancel = False
        self._lock = RLock()

    def GetTimeSlice(self):
        return self._slice

    def ConsumeAssignment(self, work_id, worker_id):
        with self._lock:
            if (self._used or self._generation != self._unit._generation
                    or work_id != self._unit.GetWorkUnitIdentifier() or worker_id != self._worker_id):
                raise ValueError("Invalid or consumed assignment")
            self._used = True

    def IsCancellationRequested(self):
        with self._lock:
            return self._cancel

    def _cancel_requested(self):
        with self._lock:
            self._cancel = True


class Work_Unit_Wait:
    """Wait for confirmed termination of one unit."""
    def __init__(self, unit):
        self._unit = unit

    def GetDependencyWorkUnitIdentifier(self):
        return self._unit.GetWorkUnitIdentifier()

    def IsReady(self):
        return self._unit.GetWorkState() in (Work_State.Completed, Work_State.Failed, Work_State.Cancelled)


class Worker_Capabilities:
    def SupportsPlacement(self, hardware_id):
        """Cooperative Python cannot guarantee physical placement."""
        return False

    def SupportsWork(self, unit):
        return isinstance(unit, Work_Unit)


class Cooperative_Worker:
    """A logical slot that executes supported work at cooperative safe points."""
    def __init__(self, worker_id=None, *, hardware_identifier=None):
        self._id = _new_identifier() if worker_id is None else worker_id
        hash(self._id)
        self._hardware_identifier = hardware_identifier
        self._hardware = (None if hardware_identifier is None or hardware_identifier == self._id else
                          Worker_Hardware(self._id, hardware_identifier))
        self._lock = RLock()
        self._owner = None
        self._state = "Idle"

    def GetWorkerIdentifier(self):
        return self._id

    def GetWorkerState(self):
        with self._lock:
            return self._state

    def GetWorkerCapabilities(self):
        return Worker_Capabilities()

    def ExecuteWork(self, unit, assignment):
        return unit.Resume(assignment, self.GetWorkerIdentifier())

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

    def _resume(self, assignment, worker_id):
        start = self._clock()
        try:
            self._prepare()
            while not assignment.IsCancellationRequested():
                with flow._activate(self._flow_context):
                    yielded = next(self._iterator)
                if yielded is not None:
                    _ready(yielded)
                    self._wait = yielded
                    return Work_State.Waiting
                if self._clock() - start >= assignment.GetTimeSlice():
                    return Work_State.Ready
            close = getattr(self._iterator, "close", None)
            if close is not None:
                close()
            return Work_State.Cancelled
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
            return Work_State.Failed

    def _cancel(self, assignment, worker_id):
        try:
            close = getattr(self._iterator, "close", None)
            if close is not None:
                with flow._activate(self._flow_context):
                    close()
            return Work_State.Cancelled
        except Exception as error:
            self._failure = error
            return Work_State.Failed


class Scheduler:
    """Owns admission, claims, resource exclusion and observation."""
    def __init__(self, clock=monotonic, wall_clock=lambda: datetime.now(timezone.utc)):
        self._id = _new_identifier()
        self._clock = clock
        self._wall_clock = wall_clock
        self._lock = RLock()
        self._work = {}
        self._workers = {}
        self._busy = {}
        self._keys = {}
        self._states = {state: [] for state in Work_State}
        self._worker_states = {state: [] for state in ("Idle", "Busy", "Unavailable", "Quarantined")}
        self._worker_state = {}
        self._worker_order = {}
        self._registration = 0
        self._revision = 0
        self._worker_revision = 0
        self._sequence = 0
        self._closed = False
        self._archive = {}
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

    def UnregisterWorker(self, worker_id):
        with self._lock:
            worker = self._workers[worker_id]
            if worker_id in self._busy or self._worker_state[worker_id] not in ("Idle", "Unavailable"):
                raise ValueError("Worker has a live or uncertain assignment")
            alternatives = [w for i, w in self._workers.items() if i != worker_id
                            and self._worker_state[i] != "Quarantined"]
            for record in self._work.values():
                if record["state"] not in TERMINAL and not any(
                        self._compatible(record["unit"], record["policy"], w) for w in alternatives):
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
    def _compatible(unit, policy, worker):
        return (policy.AllowsWorker(worker) and
                worker.GetWorkerCapabilities().SupportsWork(unit))

    def RegisterWork(self, unit):
        if not isinstance(unit, Work_Unit):
            raise TypeError("A Work_Unit is required")
        with self._lock, unit._lock:
            self._open()
            identity = unit.GetWorkUnitIdentifier()
            if identity in self._work or unit._owner is not None or unit._state != Work_State.Unregistered:
                raise ValueError("Work is already owned or has ended")
            if identity in self._retained and self._retained[identity] is not unit:
                raise ValueError("Work identity is already retained")
            policy = unit.GetSchedulingPolicy()
            deadline, timeout, minimum = unit.GetDeadline(), unit.GetTimeout(), unit.GetMinimumProcessingTime()
            if not isinstance(policy, Scheduling_Policy):
                raise TypeError("A scheduling policy is required")
            if deadline is not None and (not isinstance(deadline, datetime) or deadline.utcoffset() is None):
                raise ValueError("Deadline must be timezone aware")
            if timeout is not None and (not isinstance(timeout, timedelta) or timeout < timedelta(0)):
                raise ValueError("Timeout must be a nonnegative duration")
            if not isinstance(minimum, timedelta) or minimum < timedelta(0) or minimum.total_seconds() > MAX_TIME_SLICE:
                raise ValueError("Minimum processing time exceeds the configured budget or is invalid")
            if not any(self._worker_state[i] not in ("Quarantined", "Unavailable") and self._compatible(unit, policy, w)
                       for i, w in self._workers.items()):
                raise ValueError("No registered worker can honor the work requirements")
            for other in self._work.values():
                p = other["policy"]
                if (policy.key is not None and p.key == policy.key and other["state"] not in TERMINAL
                        and p.ordered != policy.ordered):
                    raise ValueError("Conflicting ordering policies for the same key")
            state = Work_State.Waiting if unit._wait is not None and not _ready(unit._wait) else Work_State.Ready
            self._registration += 1
            self._sequence += 1
            previous = self._archive.get(identity)
            record = dict(unit=unit, state=Work_State.Registered, policy=policy,
                worker=None, claim=None, cancel=False, deadline=deadline, timeout=timeout,
                minimum=minimum.total_seconds(), weight=unit.GetWeight(), started=unit._started, sequence=self._sequence, order=self._sequence,
                failure_on_cancel=False, registration=self._registration,
                generation=unit._generation + 1, registered_at=self._wall_clock(),
                history=list(previous.assignments) if previous else [], deferred=False)
            unit._owner = self
            unit._generation += 1
            self._work[identity] = record
            self._retained[identity] = unit
            self._registrations.setdefault(identity, []).append(
                Work_Registration_Record(self._id, identity, record["registered_at"]))
            insort(self._states[Work_State.Registered], (record["registration"], identity))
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
                unit._state = Work_State.Unregistered
                self._end_registration(identity, Work_State.Unregistered)
                self._archive[identity] = replace(self._snapshot(record), state=Work_State.Unregistered, unregistered_at=self._wall_clock())
                del self._work[identity]
                self._revision += 1

    def _end_registration(self, identity, reason):
        records = self._registrations.get(identity)
        if records and records[-1].ended is None:
            records[-1] = replace(records[-1], ended=self._wall_clock(), reason=reason)

    def _transition(self, record, state):
        identity = record["unit"].GetWorkUnitIdentifier()
        entry = (record["registration"], identity)
        self._remove_index(self._states[record["state"]], entry)
        insort(self._states[state], entry)
        record["state"] = state
        record["unit"]._set_state(state)
        if state in (Work_State.Completed, Work_State.Cancelled, Work_State.Failed):
            self._end_registration(identity, state)
        if state == Work_State.Indeterminate and record["worker"] is not None:
            self._worker_transition(record["worker"], "Quarantined")
        self._revision += 1

    def _remaining(self, record):
        limits = []
        if record["deadline"] is not None:
            limits.append((record["deadline"] - self._wall_clock()).total_seconds())
        if record["timeout"] is not None and record["started"] is not None:
            limits.append(record["timeout"].total_seconds() - (record["unit"]._bounds_clock() - record["started"]))
        return min(limits) if limits else None

    def _expire(self, record):
        record["cancel"] = True
        record["failure_on_cancel"] = True
        record["unit"]._failure = TimeoutError("Work time bound expired")
        if record["started"] is None:
            self._transition(record, Work_State.Failed)

    def _release(self, record, outcome):
        worker_id = record["worker"]
        if record["history"] and record["history"][-1].ended is None:
            record["history"][-1] = replace(record["history"][-1], ended=self._wall_clock(), outcome=outcome)
        if worker_id is not None:
            self._busy.pop(worker_id, None)
            self._worker_transition(worker_id, "Idle")
        key = record["policy"].key
        if key is not None:
            self._keys.pop(key, None)
        with record["unit"]._lock:
            record["unit"]._assignment = None
        record.update(worker=None, claim=None)

    def RequestCancellation(self, identity):
        with self._lock:
            record = self._work[identity]
            if record["state"] in TERMINAL:
                return
            record["cancel"] = True
            if record["claim"] is not None:
                record["claim"]._cancel_requested()
            if record["state"] in (Work_State.Registered, Work_State.Ready) and record["started"] is None:
                self._transition(record, Work_State.Cancelled)
            elif record["state"] == Work_State.Waiting:
                self._transition(record, Work_State.Ready)
            else:
                self._revision += 1
            self._wake_event.set()

    def _refresh(self):
        """Observe latched conditions under the current registration generation."""
        for identity, worker in self._workers.items():
            if self._worker_state[identity] in ("Idle", "Unavailable"):
                state = worker.GetWorkerState()
                if state in ("Idle", "Unavailable"):
                    self._worker_transition(identity, state)
        for record in self._work.values():
            state = record["state"]
            if state not in (Work_State.Waiting, Work_State.InFlight):
                continue
            remaining = self._remaining(record)
            if remaining is not None and remaining <= 0 and not record["cancel"]:
                self._expire(record)
                if record["claim"] is not None:
                    record["claim"]._cancel_requested()
            if state == Work_State.Waiting and record["cancel"]:
                record["unit"]._wait = None
                self._transition(record, Work_State.Ready)
                continue
            if not _ready(record["unit"].GetWaitCondition()):
                continue
            if state == Work_State.InFlight:
                self._release(record, Work_State.Ready)
            record["unit"]._wait = None
            self._transition(record, Work_State.Ready)

    def _reject_dependency(self, record):
        record["cancel"] = True
        record["failure_on_cancel"] = True
        record["unit"]._failure = ValueError("Work dependency would create a scheduling cycle")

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
            policy = record["policy"]
            if policy.ordered:
                pending.extend(r["unit"].GetWorkUnitIdentifier() for r in self._work.values()
                    if r["policy"].key == policy.key and r["sequence"] is not None
                    and r["order"] < record["order"] and r["state"] not in TERMINAL)
        return False

    def _eligible(self, record, worker):
        policy = record["policy"]
        if not self._compatible(record["unit"], policy, worker):
            return False
        if policy.key is None:
            return True
        if policy.key in self._keys:
            return False
        if policy.ordered:
            for earlier in self._work.values():
                if (earlier["order"] < record["order"]
                        and earlier["policy"].key == policy.key and earlier["state"] not in TERMINAL):
                    return False
        return True

    def _notify(self, record=None):
        self._wake_event.set()
        with self._lock:
            if self._coordinator is None:
                self._coordinator = Thread(target=self._coordinate, daemon=True)
                self._coordinator.start()

    def _coordinate(self):
        while True:
            with self._lock:
                self._refresh()
                if not any(r["state"] not in TERMINAL for r in self._work.values()):
                    self._coordinator = None
                    return
                for identity, worker in self._workers.items():
                    if self._worker_state[identity] != "Idle" or identity in self._driving:
                        continue
                    if any(r["state"] == Work_State.Ready and self._eligible(r, worker)
                           for r in self._work.values()):
                        self._driving.add(identity)
                        Thread(target=self._drive_worker, args=(worker,), daemon=True).start()
            self._wake_event.wait(0.01)
            self._wake_event.clear()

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
        with self._lock:
            if self._workers.get(worker_id) is not worker:
                return False
            if self._worker_state[worker_id] != "Idle":
                return False
            self._refresh()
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
            remaining = self._remaining(record)
            if remaining is not None and remaining < record["minimum"] and not record["cancel"]:
                record["cancel"] = True
                record["failure_on_cancel"] = True
                record["unit"]._failure = TimeoutError("Remaining time is below the minimum processing budget")
                if record["started"] is None:
                    self._transition(record, Work_State.Failed)
                    return True
            if remaining is not None and remaining <= 0 and not record["cancel"]:
                self._expire(record)
                if record["state"] == Work_State.Failed:
                    return True
            unit = record["unit"]
            if record["started"] is None:
                unit._bounds_clock = self._clock
                unit._started = record["started"] = self._clock()
            budget = MAX_TIME_SLICE if remaining is None or record["cancel"] else min(MAX_TIME_SLICE, remaining)
            claim = Work_Assignment(unit, worker_id, budget, record["generation"])
            if record["cancel"]:
                claim._cancel_requested()
            with unit._lock:
                unit._assignment = claim
                unit._wait = None
            record.update(worker=worker_id, claim=claim)
            record["history"].append(Work_Assignment_Record(unit.GetWorkUnitIdentifier(), worker_id, self._wall_clock()))
            self._busy[worker_id] = unit.GetWorkUnitIdentifier()
            self._worker_transition(worker_id, "Busy")
            if record["policy"].key is not None:
                self._keys[record["policy"].key] = unit.GetWorkUnitIdentifier()
            self._transition(record, Work_State.Running)
        try:
            state = worker.ExecuteWork(unit, claim)
            with self._lock:
                if not claim._used:
                    raise ValueError("Worker did not consume its assignment")
                if isinstance(state, In_Flight):
                    _ready(state.completion)
                    unit._wait = state.completion
                    self._transition(record, Work_State.InFlight)
                    return True
                if state not in (Work_State.Ready, Work_State.Waiting, Work_State.Completed,
                                  Work_State.Cancelled, Work_State.Failed):
                    raise ValueError("Worker returned an invalid state")
                if state == Work_State.Waiting:
                    _ready(unit._wait)
                    if self._dependency_cycle(record):
                        self._reject_dependency(record)
                        state = Work_State.Ready
                self._release(record, state)
                remaining = self._remaining(record)
                if state == Work_State.Cancelled and record["failure_on_cancel"]:
                    state = Work_State.Failed
                elif state in (Work_State.Ready, Work_State.Waiting) and record["cancel"]:
                    state = Work_State.Ready
                elif state in (Work_State.Ready, Work_State.Waiting) and remaining is not None and remaining <= 0:
                    self._expire(record)
                    state = Work_State.Ready
                if state == Work_State.Ready:
                    self._sequence += 1
                    record["sequence"] = self._sequence
                    record["deferred"] = UNFINISHED_QUEUE_POLICY == "deferred"
                self._transition(record, state)
            return True
        except BaseException:
            with self._lock:
                if record["history"] and record["history"][-1].ended is None:
                    record["history"][-1] = replace(record["history"][-1], outcome=Work_State.Indeterminate)
                self._transition(record, Work_State.Indeterminate)
            raise

    def _snapshot(self, r):
        identity = r["unit"].GetWorkUnitIdentifier()
        return Work_Snapshot(identity, r["state"], r["worker"], r["cancel"], r["weight"],
                             r["unit"]._request, tuple(r["history"]), r["registered_at"],
                             registrations=tuple(self._registrations.get(identity, ())), request_identifier=r["unit"]._request_identifier)

    def GetWorkUnit(self, identity):
        with self._lock:
            if identity not in self._work:
                return self._archive[identity]
            return self._snapshot(self._work[identity])

    def GetWorker(self, identity):
        with self._lock:
            if identity not in self._workers:
                raise KeyError(identity)
            return Worker_Snapshot(identity, self._worker_state[identity], self._busy.get(identity),
                                   self._workers[identity]._hardware, self._workers[identity]._hardware_identifier)

    def _forget(self, identity):
        """Release retained history after the owner's retention policy permits it."""
        with self._lock:
            record = self._work[identity]
            if record["state"] not in (Work_State.Completed, Work_State.Cancelled, Work_State.Failed):
                raise ValueError("Only confirmed terminal work can be forgotten")
            self._remove_index(self._states[record["state"]], (record["registration"], identity))
            del self._work[identity]
            self._retained.pop(identity, None)
            self._archive.pop(identity, None)
            self._registrations.pop(identity, None)
            self._revision += 1

    def _page(self, kind, state, limit, cursor, revision, ids):
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 256:
            raise ValueError("Page limit must be between 1 and 256")
        offset = 0
        if cursor is not None:
            if not isinstance(cursor, tuple) or len(cursor) != 5 or cursor[:4] != (self._id, kind, state, revision):
                raise ValueError("Cursor is stale or belongs to another query")
            offset = cursor[4]
            if not isinstance(offset, int) or not 0 <= offset <= len(ids):
                raise ValueError("Invalid cursor offset")
        end = offset + limit
        following = (self._id, kind, state, revision, end) if end < len(ids) else None
        page_type = Work_Unit_Page if kind == "work" else Worker_Page
        return page_type(tuple(identity for _, identity in ids[offset:end]), following)

    def ListWorkUnitsByState(self, state, limit, cursor=None):
        with self._lock:
            if not isinstance(state, Work_State):
                raise TypeError("A work state is required")
            return self._page("work", state, limit, cursor, self._revision, self._states[state])

    def ListWorkersByState(self, state, limit, cursor=None):
        with self._lock:
            if state not in self._worker_states:
                raise ValueError("Unknown worker state")
            return self._page("worker", state, limit, cursor, self._worker_revision, self._worker_states[state])

    def Close(self):
        """Stop admission and request cancellation. Live claims remain owned until confirmed."""
        with self._lock:
            self._closed = True
            for identity in self._work:
                self.RequestCancellation(identity)


class Caller_Scheduler(Scheduler):
    """Scheduler adapter that dispatches an explicitly placed call on its caller."""
    def _notify(self, record=None):
        worker_id = record["policy"].worker_id
        with self._lock:
            worker = self._workers[worker_id]
        if not self._dispatch(worker):
            raise ValueError("Caller work cannot be dispatched immediately")
