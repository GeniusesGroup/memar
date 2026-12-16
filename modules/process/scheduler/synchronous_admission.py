# For license and copyright information please see the LEGAL file in the code repository
from heapq import heapify, heappop, heappush
from itertools import count
from os import cpu_count
from threading import Condition, local

from modules.process.scheduler.primitive.weight import checked_weight


class Synchronous_Admission:
    """Admit waiting invocations by weight, preserving arrival order for equal weights.

    Nested calls on the executing thread share its slot to avoid deadlock.
    Running invocations are never preempted.
    """

    def __init__(self, max_concurrent=None):
        if max_concurrent is None:
            max_concurrent = max(1, cpu_count() or 1)
        if isinstance(max_concurrent, bool) or not isinstance(max_concurrent, int) or max_concurrent < 1:
            raise ValueError("max_concurrent must be a positive integer")
        self._limit = max_concurrent
        self._running = 0
        self._queue = []
        self._sequence = count()
        self._condition = Condition()
        self._local = local()

    def __call__(self, weight, operation):
        weight = checked_weight(weight)
        if getattr(self._local, "active", False):
            return operation()

        with self._condition:
            entry = (-weight, next(self._sequence))
            heappush(self._queue, entry)
            self._condition.notify_all()
            try:
                while self._running >= self._limit or self._queue[0] is not entry:
                    self._condition.wait()
                heappop(self._queue)
                self._running += 1
                self._condition.notify_all()
            except BaseException:
                if entry in self._queue:
                    self._queue.remove(entry)
                    heapify(self._queue)
                    self._condition.notify_all()
                raise
        self._local.active = True
        try:
            return operation()
        finally:
            self._local.active = False
            with self._condition:
                self._running -= 1
                self._condition.notify_all()
