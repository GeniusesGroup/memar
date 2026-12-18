# For license and copyright information please see the LEGAL file in the code repository
"""Deterministic scheduler and a latched resource notification for tests."""
from threading import Event, RLock

from modules.process.scheduler.scheduler import Scheduler, Work_Unit_State


class Manual_Scheduler(Scheduler):
    def _notify(self, record=None):
        pass


class _Signal_Event(Event):
    def __init__(self, signal):
        super().__init__()
        self.signal = signal

    def set(self):
        with self.signal.lock:
            super().set()
            listeners, self.signal.listeners = self.signal.listeners, []
        for assigner in listeners:
            try:
                assigner.Assign__Work_Unit_State(Work_Unit_State.Ready)
            except ValueError:
                pass


class Signal:
    def __init__(self):
        self.lock = RLock()
        self.listeners = []
        self.event = self.ready = _Signal_Event(self)

    def __call__(self, assigner):
        with self.lock:
            ready = self.event.is_set()
            if not ready:
                self.listeners.append(assigner)
        if ready:
            assigner.Assign__Work_Unit_State(Work_Unit_State.Ready)


def register(scheduler, unit, deadline=None, timeout=None):
    if unit._owner is not None:
        raise ValueError("Test bounds must be set before registration")
    if deadline is not None:
        unit._deadline = deadline
    if timeout is not None:
        unit._timeout = timeout
    scheduler.RegisterWork(unit)
    return unit.GetWorkUnitIdentifier()


def dispatch(scheduler, worker, budget):
    from modules.process.scheduler.config.scheduler import MAX_TIME_SLICE
    if type(budget) not in (int, float) or budget != MAX_TIME_SLICE:
        raise ValueError("Tests use the configured assignment budget")
    return scheduler._dispatch(worker)


def refresh(scheduler, identity):
    with scheduler._lock:
        if identity not in scheduler._work:
            raise KeyError(identity)
    scheduler._refresh()
