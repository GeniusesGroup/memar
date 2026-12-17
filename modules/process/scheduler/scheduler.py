# For license and copyright information please see the LEGAL file in the code repository
"""Cooperative realization of the Process Scheduler contracts."""
from dataclasses import dataclass
from bisect import bisect_left, insort
from datetime import datetime, timedelta, timezone
from enum import Enum
from importlib import import_module
from threading import RLock
from time import monotonic
from uuid import uuid4
from weakref import WeakSet

from modules.process.scheduler.primitive.weight import checked_weight

flow = import_module("modules.process.control-flow.flow")
_generators = WeakSet()
_generators_lock = RLock()


class Work_State(Enum):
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


def _slice(value):
    from math import isfinite
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value) or value <= 0:
        raise ValueError("A time slice must be positive and finite")
    return value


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

    def __post_init__(self):
        if self.key is not None:
            hash(self.key)
        if self.ordered and self.key is None:
            raise ValueError("Ordering requires a scheduling key")

    def AllowsWorker(self, worker):
        return self.worker_id is None or self.worker_id == worker.GetWorkerID()


@dataclass(frozen=True)
class Work_Snapshot:
    id: str
    state: Work_State
    worker_id: object
    cancellation_requested: bool
    weight: int


@dataclass(frozen=True)
class Worker_Snapshot:
    id: str
    state: str
    work_id: object


@dataclass(frozen=True)
class Page:
    ids: tuple
    cursor: object


class Work_Unit:
    """One invocation. Its continuation and result remain with the unit."""
    def __init__(self, weight):
        self._id = str(uuid4())
        self._weight = checked_weight(weight)
        self._lock = RLock()
        self._owner = None
        self._assignment = None
        self._state = Work_State.Registered
        self._wait = None
        self._failure = None
        self._result = None

    def GetWorkUnitID(self):
        return self._id

    def GetWeight(self):
        return self._weight

    def RegisterWithScheduler(self, scheduler_id):
        with self._lock:
            if self._owner is not None and self._owner != scheduler_id:
                raise ValueError("Work belongs to another scheduler")
            self._owner = scheduler_id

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
            assignment.ConsumeAssignment(self.GetWorkUnitID(), worker_id)
        if assignment.IsCancellationRequested():
            return self._cancel(assignment, worker_id)
        return self._resume(assignment, worker_id)

    def _cancel(self, assignment, worker_id):
        return Work_State.Cancelled

    def _resume(self, assignment, worker_id):
        raise NotImplementedError


class Work_Assignment:
    """A single-use permission issued by the scheduler."""
    def __init__(self, unit, worker_id):
        self._unit = unit
        self._worker_id = worker_id
        self._used = False
        self._cancel = False
        self._lock = RLock()

    def ConsumeAssignment(self, work_id, worker_id):
        with self._lock:
            if self._used or work_id != self._unit.GetWorkUnitID() or worker_id != self._worker_id:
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

    def GetDependencyWorkUnitID(self):
        return self._unit.GetWorkUnitID()

    def IsReady(self):
        return self._unit.GetWorkState() in (Work_State.Completed, Work_State.Failed, Work_State.Cancelled)


class Cooperative_Worker:
    """A logical slot that runs supported work at cooperative safe points."""
    def __init__(self, worker_id):
        self._id = worker_id

    def GetWorkerID(self):
        return self._id

    def CanRun(self, unit):
        return isinstance(unit, Work_Unit)

    def RunSlice(self, unit, assignment, time_slice):
        _slice(time_slice)
        return unit.Resume(assignment, self.GetWorkerID())


class Generator_Work_Unit(Work_Unit):
    def __init__(self, factory, weight, clock=monotonic):
        super().__init__(weight)
        self._factory = factory
        self._iterator = None
        self._clock = clock
        self._flow_context = flow.Flow_Context()
        self._slice = None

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
                if self._clock() - start >= self._slice:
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
    def __init__(self, clock=monotonic, wall_clock=lambda: datetime.now(timezone.utc), selection=None):
        self._id = str(uuid4())
        self._clock = clock
        self._wall_clock = wall_clock
        self._selection = selection
        self._lock = RLock()
        self._work = {}
        self._workers = {}
        self._busy = {}
        self._keys = {}
        self._states = {state: [] for state in Work_State}
        self._worker_states = {state: [] for state in ("Idle", "Busy", "Quarantined")}
        self._worker_state = {}
        self._worker_order = {}
        self._registration = 0
        self._revision = 0
        self._worker_revision = 0
        self._sequence = 0
        self._closed = False

    def GetSchedulerID(self):
        return self._id

    def RegisterWorker(self, worker):
        with self._lock:
            self._open()
            identity = worker.GetWorkerID()
            if identity in self._workers:
                raise ValueError("Worker is already registered")
            self._workers[identity] = worker
            self._registration += 1
            self._worker_order[identity] = self._registration
            self._worker_state[identity] = "Idle"
            insort(self._worker_states["Idle"], (self._registration, identity))
            self._worker_revision += 1

    def UnregisterWorker(self, worker_id):
        with self._lock:
            if worker_id in self._busy:
                raise ValueError("Worker has a live or uncertain assignment")
            if any(r["policy"].worker_id == worker_id and r["state"] not in TERMINAL
                   for r in self._work.values()):
                raise ValueError("Worker has pending explicitly placed work")
            self._remove_index(self._worker_states["Idle"], (self._worker_order[worker_id], worker_id))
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
        self._worker_revision += 1

    def _open(self):
        if self._closed:
            raise ValueError("Scheduler is closed")

    def RegisterWork(self, unit):
        with self._lock:
            self._open()
            identity = unit.GetWorkUnitID()
            if identity in self._work:
                raise ValueError("Work is already registered")
            unit.RegisterWithScheduler(self._id)
            self._registration += 1
            self._work[identity] = dict(unit=unit, state=Work_State.Registered,
                policy=Scheduling_Policy(), worker=None, claim=None, cancel=False,
                deadline=None, timeout=None, started=None, sequence=None, failure_on_cancel=False,
                registration=self._registration)
            insort(self._states[Work_State.Registered], (self._registration, identity))
            self._revision += 1
            return identity

    def SubmitWork(self, unit):
        return self.SubmitWithPolicy(unit, Scheduling_Policy())

    def SubmitWithPolicy(self, unit, policy):
        return self.SubmitBoundedWork(unit, policy, None, None)

    def SubmitBoundedWork(self, unit, policy, deadline, timeout):
        if not isinstance(policy, Scheduling_Policy):
            raise TypeError("A scheduling policy is required")
        if deadline is not None and (not isinstance(deadline, datetime) or deadline.utcoffset() is None):
            raise ValueError("Deadline must be timezone aware")
        if timeout is not None and (not isinstance(timeout, timedelta) or timeout < timedelta(0)):
            raise ValueError("Timeout must be a nonnegative duration")
        with self._lock:
            self._open()
            if policy.worker_id is not None:
                worker = self._workers.get(policy.worker_id)
                if worker is None or not worker.CanRun(unit):
                    raise ValueError("Selected worker is unavailable or cannot run this work")
            identity = unit.GetWorkUnitID()
            if identity not in self._work:
                self.RegisterWork(unit)
            record = self._work[identity]
            if record["unit"] is not unit or record["state"] != Work_State.Registered:
                raise ValueError("Work can be submitted only once")
            if policy.key is not None:
                for other in self._work.values():
                    p = other["policy"]
                    if other is not record and p.key == policy.key and other["state"] not in TERMINAL and p.ordered != policy.ordered:
                        raise ValueError("Conflicting ordering policies for the same key")
            self._sequence += 1
            record.update(policy=policy, deadline=deadline, timeout=timeout, sequence=self._sequence)
            self._transition(record, Work_State.Ready)
            return identity

    def _transition(self, record, state):
        identity = record["unit"].GetWorkUnitID()
        entry = (record["registration"], identity)
        self._remove_index(self._states[record["state"]], entry)
        insort(self._states[state], entry)
        record["state"] = state
        record["unit"]._set_state(state)
        if state == Work_State.Indeterminate and record["worker"] is not None:
            self._worker_transition(record["worker"], "Quarantined")
        self._revision += 1

    def _remaining(self, record):
        limits = []
        if record["deadline"] is not None:
            limits.append((record["deadline"] - self._wall_clock()).total_seconds())
        if record["timeout"] is not None and record["started"] is not None:
            limits.append(record["timeout"].total_seconds() - (self._clock() - record["started"]))
        return min(limits) if limits else None

    def _expire(self, record):
        record["cancel"] = True
        record["failure_on_cancel"] = True
        record["unit"]._failure = TimeoutError("Work time bound expired")
        if record["started"] is None:
            self._transition(record, Work_State.Failed)

    def _release(self, record):
        worker_id = record["worker"]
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

    def ReconsiderWork(self, identity):
        with self._lock:
            record = self._work[identity]
            state = record["state"]
            if state not in (Work_State.Waiting, Work_State.InFlight):
                return
            if state == Work_State.Waiting and self._dependency_cycle(record):
                self._reject_dependency(record)
                self._transition(record, Work_State.Ready)
                return
            remaining = self._remaining(record)
            if remaining is not None and remaining <= 0:
                self._expire(record)
                if record["claim"] is not None:
                    record["claim"]._cancel_requested()
            if not _ready(record["unit"].GetWaitCondition()):
                if record["cancel"] and state == Work_State.Waiting:
                    self._transition(record, Work_State.Ready)
                return
            if state == Work_State.InFlight:
                self._release(record)
            self._transition(record, Work_State.Ready)

    def _reject_dependency(self, record):
        record["cancel"] = True
        record["failure_on_cancel"] = True
        record["unit"]._failure = ValueError("Work dependency would create a scheduling cycle")

    def _dependency_cycle(self, origin):
        wait = origin["unit"]._wait
        if not isinstance(wait, Work_Unit_Wait):
            return False
        target = wait.GetDependencyWorkUnitID()
        origin_id = origin["unit"].GetWorkUnitID()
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
                pending.append(condition.GetDependencyWorkUnitID())
            policy = record["policy"]
            if policy.ordered and record["sequence"] is not None:
                pending.extend(r["unit"].GetWorkUnitID() for r in self._work.values()
                    if r["policy"].key == policy.key and r["sequence"] is not None
                    and r["sequence"] < record["sequence"] and r["state"] not in TERMINAL)
        return False

    def _eligible(self, record, worker):
        policy = record["policy"]
        if not policy.AllowsWorker(worker) or not worker.CanRun(record["unit"]):
            return False
        if policy.key is None:
            return True
        if policy.key in self._keys:
            return False
        if policy.ordered:
            for earlier in self._work.values():
                if (earlier["sequence"] is not None and earlier["sequence"] < record["sequence"]
                        and earlier["policy"].key == policy.key and earlier["state"] not in TERMINAL):
                    return False
        return True

    def RunNext(self, worker, time_slice):
        time_slice = _slice(time_slice)
        worker_id = worker.GetWorkerID()
        with self._lock:
            self._open()
            if self._workers.get(worker_id) is not worker:
                raise ValueError("Worker is not registered")
            if worker_id in self._busy:
                return False
            for identity, record in self._work.items():
                if record["state"] in (Work_State.Waiting, Work_State.InFlight):
                    self.ReconsiderWork(identity)
            candidates = [r for r in self._work.values()
                          if r["state"] == Work_State.Ready and self._eligible(r, worker)]
            candidates.sort(key=lambda r: (-r["unit"].GetWeight(), r["sequence"]))
            if self._selection is None or not candidates:
                record = candidates[0] if candidates else None
            else:
                snapshots = tuple(self.GetWorkUnit(r["unit"].GetWorkUnitID()) for r in candidates)
                chosen = self._selection(snapshots, worker)
                if chosen is None:
                    return False
                record = next((r for r in candidates if r["unit"].GetWorkUnitID() == chosen), None)
                if (self._workers.get(worker_id) is not worker or worker_id in self._busy or
                        record is None or record["state"] != Work_State.Ready or not self._eligible(record, worker)):
                    raise ValueError("Selection did not choose eligible work")
            if record is None:
                return False
            remaining = self._remaining(record)
            if remaining is not None and remaining <= 0 and not record["cancel"]:
                self._expire(record)
                if record["state"] == Work_State.Failed:
                    return True
            if record["started"] is None:
                record["started"] = self._clock()
            remaining = self._remaining(record)
            if remaining is not None and remaining > 0 and not record["cancel"]:
                time_slice = min(time_slice, remaining)
            unit = record["unit"]
            claim = Work_Assignment(unit, worker_id)
            if record["cancel"]:
                claim._cancel_requested()
            with unit._lock:
                unit._assignment = claim
            record.update(worker=worker_id, claim=claim)
            self._busy[worker_id] = unit.GetWorkUnitID()
            self._worker_transition(worker_id, "Busy")
            if record["policy"].key is not None:
                self._keys[record["policy"].key] = unit.GetWorkUnitID()
            self._transition(record, Work_State.Running)
            if isinstance(unit, Generator_Work_Unit):
                unit._slice = time_slice
        try:
            state = worker.RunSlice(unit, claim, time_slice)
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
                self._release(record)
                remaining = self._remaining(record)
                if state == Work_State.Cancelled and record["failure_on_cancel"]:
                    state = Work_State.Failed
                elif state in (Work_State.Ready, Work_State.Waiting) and record["cancel"]:
                    state = Work_State.Ready
                elif state in (Work_State.Ready, Work_State.Waiting) and remaining is not None and remaining <= 0:
                    self._expire(record)
                    state = Work_State.Ready
                self._transition(record, state)
            return True
        except BaseException:
            with self._lock:
                # The worker may still access the resource. Keep the claim and key.
                self._transition(record, Work_State.Indeterminate)
            raise

    def GetWorkUnit(self, identity):
        with self._lock:
            r = self._work[identity]
            return Work_Snapshot(identity, r["state"], r["worker"], r["cancel"], r["unit"].GetWeight())

    def GetWorker(self, identity):
        with self._lock:
            if identity not in self._workers:
                raise KeyError(identity)
            work = self._busy.get(identity)
            return Worker_Snapshot(identity, self._worker_state[identity], work)

    def _forget(self, identity):
        """Release retained history after the owner's retention policy permits it."""
        with self._lock:
            record = self._work[identity]
            if record["state"] not in (Work_State.Completed, Work_State.Cancelled, Work_State.Failed):
                raise ValueError("Only confirmed terminal work can be forgotten")
            self._remove_index(self._states[record["state"]], (record["registration"], identity))
            del self._work[identity]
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
        return Page(tuple(identity for _, identity in ids[offset:end]), following)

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
        """Stop admission. Live claims remain owned until confirmed."""
        with self._lock:
            self._closed = True
