# For license and copyright information please see the LEGAL file in the code repository
"""Deterministic access to scheduler internals for unit tests."""
from modules.process.scheduler.scheduler import Scheduler


class Manual_Scheduler(Scheduler):
    def _notify(self, record=None):
        pass


def requirements(*, key=None, worker_id=None, hardware_id=None, ordered=False):
    result = dict(exclusive_id=key, worker_id=worker_id, hardware_id=hardware_id)
    if ordered:
        result["ordered"] = True
    return result


def register(scheduler, unit, policy=None, deadline=None, timeout=None):
    if policy is not None or deadline is not None or timeout is not None:
        if unit._owner is not None:
            raise ValueError("Test requirements must be set before registration")
        if policy is not None:
            unit._exclusive_id = policy["exclusive_id"]
            unit._worker_id = policy["worker_id"]
            unit._hardware_id = policy["hardware_id"]
            if policy.get("ordered", False):
                scheduler._preserve_resource_order = True
        if deadline is not None:
            unit._deadline = deadline
        if timeout is not None:
            unit._timeout = timeout
    return scheduler.RegisterWork(unit)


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
