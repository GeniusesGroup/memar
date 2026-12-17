# For license and copyright information please see the LEGAL file in the code repository
"""Regression expectations for scheduler review boundaries."""
from modules.process.scheduler.tests.support import requirements
import unittest
from threading import Event, Thread

from modules.process.scheduler.scheduler import (
    Cooperative_Worker, Generator_Work_Unit, Work_State, Work_Unit,
)
from modules.process.scheduler.tests.support import Manual_Scheduler

BUDGET_SECONDS = 15


class Signal:
    def __init__(self):
        self.event = Event()

    def IsReady(self):
        return self.event.is_set()


class BrokenSignal:
    def IsReady(self):
        raise ValueError("probe failed")


class DeviceWork(Work_Unit):
    def __init__(self, signal, **requirements):
        super().__init__(3, **requirements)
        self.signal = signal
        self.started = False

    def _resume(self):
        if not self.started:
            self.started = True
            self._wait = self.signal
            return Work_State.InFlight
        return Work_State.Completed


class ReviewBoundaries(unittest.TestCase):
    def setUp(self):
        self.scheduler = Manual_Scheduler()
        self.worker = Cooperative_Worker("worker")
        self.scheduler.RegisterWorker(self.worker)

    def test_failed_wait_probe_allows_work_owned_cleanup(self):
        closed = []
        def work():
            try:
                yield BrokenSignal()
            finally:
                closed.append(True)
        unit = Generator_Work_Unit(work, 3)
        self.scheduler.RegisterWork(unit)
        self.scheduler._dispatch(self.worker)
        self.assertEqual(unit.GetWorkState(), Work_State.Waiting)
        self.scheduler._refresh()
        self.scheduler._dispatch(self.worker)
        self.assertEqual(unit.GetWorkState(), Work_State.Failed)
        self.assertIsInstance(unit._failure, ValueError)
        self.assertEqual(closed, [True])

    def test_inflight_state_retains_access_until_confirmed(self):
        signal = Signal()
        unit = DeviceWork(signal, **requirements(key="flow"))
        self.scheduler.RegisterWork(unit)
        self.scheduler._dispatch(self.worker)
        self.assertEqual(unit.GetWorkState(), Work_State.InFlight)
        self.scheduler._refresh()
        self.assertIn("flow", self.scheduler._keys)
        signal.event.set()
        self.scheduler._refresh()
        self.assertNotIn("flow", self.scheduler._keys)
        self.scheduler._dispatch(self.worker)
        self.assertEqual(unit.GetWorkState(), Work_State.Completed)

    def test_failed_inflight_probe_keeps_access_and_history_open(self):
        unit = DeviceWork(BrokenSignal(), **requirements(key="flow"))
        identity = self.scheduler.RegisterWork(unit)
        self.scheduler._dispatch(self.worker)
        self.scheduler._refresh()
        self.assertEqual(unit.GetWorkState(), Work_State.Indeterminate)
        self.assertIn("flow", self.scheduler._keys)
        self.assertEqual(self.worker.GetWorkerState(), "Quarantined")
        self.assertIsNone(self.scheduler._histories[identity][-1].ended)
        with self.assertRaises(ValueError):
            self.scheduler.UnregisterWorker("worker")

    def test_unavailable_worker_is_not_an_alternative(self):
        other = Cooperative_Worker("unavailable")
        other._set_state("Unavailable")
        self.scheduler.RegisterWorker(other)
        unit = Generator_Work_Unit(lambda: iter([]), 3)
        self.scheduler.RegisterWork(unit)
        with self.assertRaises(ValueError):
            self.scheduler.UnregisterWorker("worker")

    def test_worker_state_rechecked_after_refresh(self):
        unit = Generator_Work_Unit(lambda: iter([]), 3)
        self.scheduler.RegisterWork(unit)
        self.worker._set_state("Unavailable")
        self.assertFalse(self.scheduler._dispatch(self.worker))
        self.assertEqual(unit.GetWorkState(), Work_State.Ready)

    def test_wait_probe_does_not_hold_scheduler_lock(self):
        entered, release, registered = Event(), Event(), Event()
        class SlowSignal:
            def IsReady(self):
                entered.set()
                release.wait(2)
                return False
        def work():
            yield SlowSignal()
        unit = Generator_Work_Unit(work, 3)
        # Publish without probing, as required of a wait producer.
        class WaitingWork(Work_Unit):
            def _resume(self):
                self._wait = SlowSignal()
                return Work_State.Waiting
        unit = WaitingWork(3)
        self.scheduler.RegisterWork(unit)
        self.scheduler._dispatch(self.worker)
        entered.clear()
        poll = Thread(target=self.scheduler._dispatch, args=(self.worker,))
        poll.start()
        self.assertTrue(entered.wait(1))
        def register():
            self.scheduler.RegisterWork(Generator_Work_Unit(lambda: iter([]), 1))
            registered.set()
        register_thread = Thread(target=register)
        register_thread.start()
        try:
            self.assertTrue(registered.wait(0.5))
        finally:
            release.set()
            poll.join(2)
            register_thread.join(2)


    def test_stale_probe_cannot_wake_a_new_registration(self):
        entered, release = Event(), Event()
        class RacedSignal:
            def IsReady(self):
                entered.set()
                release.wait(2)
                return True
        signal = RacedSignal()
        class WaitingWork(Work_Unit):
            def _resume(self):
                self._wait = signal
                return Work_State.Waiting
        unit = WaitingWork(3)
        identity = self.scheduler.RegisterWork(unit)
        self.scheduler._dispatch(self.worker)
        poll = Thread(target=self.scheduler._refresh)
        poll.start()
        try:
            self.assertTrue(entered.wait(1))
            self.scheduler.UnregisterWork(identity)
            self.scheduler.RegisterWork(unit)
        finally:
            release.set()
            poll.join(2)
        self.assertFalse(poll.is_alive())
        self.assertEqual(unit.GetWorkState(), Work_State.Waiting)

    def test_reused_inflight_condition_retains_uncertain_access(self):
        signal = Signal()
        class ReusingWork(Work_Unit):
            def _resume(self):
                self._wait = signal
                return Work_State.InFlight
        unit = ReusingWork(3, **requirements(key="flow"))
        self.scheduler.RegisterWork(unit)
        self.scheduler._dispatch(self.worker)
        signal.event.set()
        self.scheduler._refresh()
        with self.assertRaises(ValueError):
            self.scheduler._dispatch(self.worker)
        self.assertEqual(unit.GetWorkState(), Work_State.Indeterminate)
        self.assertIn("flow", self.scheduler._keys)
        self.assertEqual(self.worker.GetWorkerState(), "Quarantined")

    def test_worker_cannot_change_the_work_result(self):
        class MisreportingWorker(Cooperative_Worker):
            def Dispatch(self, unit):
                super().Dispatch(unit)
                return Work_State.Completed
        worker = MisreportingWorker("other")
        self.scheduler.RegisterWorker(worker)
        unit = Generator_Work_Unit(lambda: iter([None]), 3)
        self.scheduler.RegisterWork(unit)
        # Make the unit yield a wait, so the reported completion is false.
        class WaitingWork(Work_Unit):
            def _resume(self):
                self._wait = Signal()
                return Work_State.Waiting
        self.scheduler.UnregisterWork(unit.GetWorkUnitIdentifier())
        unit = WaitingWork(3)
        self.scheduler.RegisterWork(unit)
        with self.assertRaises(ValueError):
            self.scheduler._dispatch(worker)
        self.assertEqual(unit.GetWorkState(), Work_State.Indeterminate)


    def test_coordinator_recovers_after_transient_failure(self):
        from modules.process.scheduler.scheduler import Scheduler
        class FlakyScheduler(Scheduler):
            def __init__(self):
                super().__init__()
                self.first = True
            def _refresh(self):
                if self.first:
                    self.first = False
                    raise RuntimeError("temporary coordinator failure")
                return super()._refresh()
        completed = Event()
        def work():
            completed.set()
            yield from ()
        scheduler = FlakyScheduler()
        scheduler.RegisterWorker(Cooperative_Worker())
        try:
            scheduler.RegisterWork(Generator_Work_Unit(work, 1))
            self.assertTrue(completed.wait(1))
        finally:
            scheduler.Close()


    def test_unclaimed_busy_worker_is_quarantined(self):
        unit = Generator_Work_Unit(lambda: iter([]), 3)
        self.scheduler.RegisterWork(unit)
        self.worker._set_state("Busy")
        self.scheduler._refresh()
        self.assertEqual(self.worker.GetWorkerState(), "Quarantined")
        self.assertFalse(self.scheduler._dispatch(self.worker))
        self.assertEqual(unit.GetWorkState(), Work_State.Ready)


    def test_observation_reports_the_admitted_weight(self):
        from modules.process.scheduler.services.observations import Get_Work_Unit, Get_Work_Unit_Request
        unit = Generator_Work_Unit(lambda: iter([]), 3)
        identity = self.scheduler.RegisterWork(unit)
        # A nonconforming owner must not rewrite the scheduler's admission facts.
        unit._weight = 9
        result, error = Get_Work_Unit(self.scheduler, lambda *_: True).Invoke(Get_Work_Unit_Request(identity))
        self.assertIsNone(error)
        self.assertEqual(result.GetWeight(), 3)


    def test_completed_flight_does_not_retain_device_signal(self):
        import gc
        import weakref
        class TemporaryFlight(Work_Unit):
            def __init__(self):
                super().__init__(3)
                self.started = False
            def _resume(self):
                if not self.started:
                    self.started = True
                    self._wait = Signal()
                    self.signal_ref = weakref.ref(self._wait)
                    return Work_State.InFlight
                return Work_State.Completed
        unit = TemporaryFlight()
        self.scheduler.RegisterWork(unit)
        self.scheduler._dispatch(self.worker)
        unit._wait.event.set()
        self.scheduler._refresh()
        gc.collect()
        self.assertIsNone(unit.signal_ref())
