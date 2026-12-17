# For license and copyright information please see the LEGAL file in the code repository
"""Unit expectations for scheduler admission, ownership and graph history."""
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from pathlib import Path
from threading import Event

TOP = next(path for path in Path(__file__).resolve().parents if (path / "modules").is_dir())
sys.path.insert(0, str(TOP))

from modules.process.scheduler.scheduler import (
    Cooperative_Worker, Generator_Work_Unit, Scheduler, Scheduling_Policy, Work_State, Worker_Capabilities,
)


class Manual_Scheduler(Scheduler):
    def _notify(self, record=None):
        pass


class Signal:
    def __init__(self):
        self.event = Event()

    def IsReady(self):
        return self.event.is_set()


def unit(**requirements):
    def run():
        yield
        return "done"
    return Generator_Work_Unit(run, 4, **requirements)


class RegistrationTests(unittest.TestCase):
    def setUp(self):
        self.scheduler = Manual_Scheduler()
        self.worker = Cooperative_Worker("slot", hardware_identifier="device")
        self.scheduler.RegisterWorker(self.worker)

    def test_registration_refusal_is_atomic(self):
        work = unit(policy=Scheduling_Policy(worker_id="missing"))
        with self.assertRaises(ValueError):
            self.scheduler.RegisterWork(work)
        self.assertEqual(work.GetWorkState(), Work_State.Unregistered)
        self.assertEqual(self.scheduler.ListWorkUnitsByState(Work_State.Ready, 10).ids, ())
        other = Manual_Scheduler()
        other.RegisterWorker(Cooperative_Worker("missing"))
        other.RegisterWork(work)
        self.assertEqual(work.GetWorkState(), Work_State.Ready)

    def test_one_scheduler_owns_a_unit(self):
        work = unit()
        other = Manual_Scheduler()
        other.RegisterWorker(Cooperative_Worker("other"))
        def register(scheduler):
            try:
                scheduler.RegisterWork(work)
                return True
            except ValueError:
                return False
        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertEqual(sum(pool.map(register, (self.scheduler, other))), 1)

    def test_unregister_preserves_progress_and_refuses_terminal_restart(self):
        work = unit()
        self.scheduler.RegisterWork(work)
        self.scheduler.UnregisterWork(work.GetWorkUnitIdentifier())
        self.scheduler.RegisterWork(work)
        self.scheduler._dispatch(self.worker)
        self.scheduler._dispatch(self.worker)
        self.assertEqual(work.GetResult(), "done")
        records = self.scheduler.GetWorkUnit(work.GetWorkUnitIdentifier()).GetWorkRegistrationRecords()
        self.assertEqual([r.reason for r in records], [Work_State.Unregistered, Work_State.Completed])
        self.assertTrue(all(r.ended is not None for r in records))
        with self.assertRaises(ValueError):
            self.scheduler.RegisterWork(work)

    def test_last_compatible_worker_cannot_be_removed(self):
        self.scheduler.RegisterWork(unit())
        with self.assertRaises(ValueError):
            self.scheduler.UnregisterWorker("slot")

    def test_minimum_and_placement_are_validated(self):
        with self.assertRaises(ValueError):
            self.scheduler.RegisterWork(unit(minimum=timedelta(seconds=2)))
        with self.assertRaises(ValueError):
            self.scheduler.RegisterWork(unit(policy=Scheduling_Policy(worker_id="missing")))

    def test_history_and_endpoint_references(self):
        work = unit(identifier="work", request_identifier="request")
        self.scheduler.RegisterWork(work)
        self.scheduler._dispatch(self.worker)
        snapshot = self.scheduler.GetWorkUnit(work.GetWorkUnitIdentifier())
        self.assertEqual(snapshot.request.work_id, "work")
        self.assertEqual(snapshot.request.request_id, "request")
        self.assertEqual(snapshot.assignments[0].worker_id, "slot")
        self.assertIsNotNone(snapshot.assignments[0].ended)
        self.assertEqual(self.scheduler.GetWorker("slot").hardware.hardware_id, "device")

    def test_same_subject_reuses_identity_without_a_self_edge(self):
        work = unit(identifier="request", request_identifier="request")
        self.scheduler.RegisterWork(work)
        snapshot = self.scheduler.GetWorkUnit(work.GetWorkUnitIdentifier())
        self.assertIsNone(snapshot.request)
        self.assertEqual(snapshot.GetAssociatedRequestIdentifier(), ("request", True))
        worker = Cooperative_Worker("hardware", hardware_identifier="hardware")
        self.scheduler.RegisterWorker(worker)
        snapshot = self.scheduler.GetWorker("hardware")
        self.assertIsNone(snapshot.hardware)
        self.assertEqual(snapshot.GetAssociatedHardwareIdentifier(), ("hardware", True))

    def test_hardware_placement_requires_a_guarantee(self):
        work = unit(policy=Scheduling_Policy(hardware_id="device"))
        with self.assertRaises(ValueError):
            self.scheduler.RegisterWork(work)

    def test_supported_hardware_placement_is_checked(self):
        class Capabilities(Worker_Capabilities):
            def SupportsPlacement(self, hardware_id):
                return hardware_id == "device"

        class Device_Worker(Cooperative_Worker):
            def GetWorkerCapabilities(self):
                return Capabilities()

        self.scheduler.RegisterWorker(Device_Worker("device-slot", hardware_identifier="device"))
        work = unit(policy=Scheduling_Policy(hardware_id="device"))
        self.scheduler.RegisterWork(work)
        self.assertFalse(self.scheduler._dispatch(self.worker))
        self.assertTrue(self.scheduler._dispatch(self.scheduler._workers["device-slot"]))

    def test_unregistered_wait_keeps_continuation_and_invalidates_old_generation(self):
        signal = Signal()
        seen = []
        def run():
            seen.append("start")
            yield signal
            seen.append("finish")
            return 3
        work = Generator_Work_Unit(run, 1)
        self.scheduler.RegisterWork(work)
        self.scheduler._dispatch(self.worker)
        old_generation = work._generation
        self.scheduler.UnregisterWork(work.GetWorkUnitIdentifier())
        self.assertGreater(work._generation, old_generation)
        signal.event.set()
        self.scheduler.RegisterWork(work)
        self.scheduler._dispatch(self.worker)
        self.assertEqual(seen, ["start", "finish"])
        self.assertEqual(work.GetResult(), 3)

    def test_requirements_can_only_change_after_unregister(self):
        work = unit()
        self.scheduler.RegisterWork(work)
        with self.assertRaises(ValueError):
            work.ConfigureRequirements(Scheduling_Policy(worker_id="slot"))
        self.scheduler.UnregisterWork(work.GetWorkUnitIdentifier())
        work.ConfigureRequirements(Scheduling_Policy(worker_id="slot"))
        self.scheduler.RegisterWork(work)
        self.assertEqual(work.GetWorkState(), Work_State.Ready)

    def test_public_dispatch_methods_are_absent(self):
        for name in ("RunNext", "SubmitWork", "SubmitWithPolicy", "SubmitBoundedWork", "ReconsiderWork"):
            self.assertFalse(hasattr(self.scheduler, name), name)
        self.assertFalse(hasattr(unit(), "RegisterWithScheduler"))

    def test_registered_work_is_driven_without_caller_dispatch(self):
        done = Event()
        def run():
            done.set()
            if False:
                yield
        scheduler = Scheduler()
        scheduler.RegisterWorker(Cooperative_Worker("auto"))
        scheduler.RegisterWork(Generator_Work_Unit(run, 1))
        self.assertTrue(done.wait(2))
        scheduler.Close()


if __name__ == "__main__":
    unittest.main()
