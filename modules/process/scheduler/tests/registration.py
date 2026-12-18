# For license and copyright information please see the LEGAL file in the code repository
"""Unit expectations for scheduler admission, ownership and graph history."""
BUDGET_SECONDS = 10
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from pathlib import Path
from threading import Event

TOP = next(path for path in Path(__file__).resolve().parents if (path / "modules").is_dir())
sys.path.insert(0, str(TOP))

from modules.process.scheduler.tests.support import Signal

from modules.process.scheduler.scheduler import (
    Cooperative_Worker, Generator_Work_Unit, Scheduler, Work_Unit_State,
)


class Manual_Scheduler(Scheduler):
    def _notify(self, record=None):
        pass




def unit(**requirements):
    def run():
        yield
        return "done"
    return Generator_Work_Unit(run, 4, **requirements)


class RegistrationTests(unittest.TestCase):
    def setUp(self):
        self.scheduler = Manual_Scheduler()
        self.worker = Cooperative_Worker("slot")
        self.scheduler.RegisterWorker(self.worker)

    def test_registration_refusal_is_atomic(self):
        work = unit()
        empty = Manual_Scheduler()
        with self.assertRaises(ValueError):
            empty.RegisterWork(work)
        self.assertEqual(work.GetWorkUnitState(), Work_Unit_State.Ready)
        self.assertEqual(empty._list_work_units_by_state(Work_Unit_State.Ready, 10).ids, ())
        other = Manual_Scheduler()
        other.RegisterWorker(Cooperative_Worker("missing"))
        other.RegisterWork(work)
        self.assertEqual(work.GetWorkUnitState(), Work_Unit_State.Ready)

    def test_worker_affinity_refuses_mismatch_and_dispatches_on_bound_worker(self):
        wrong_worker = Cooperative_Worker("other-slot")
        self.scheduler.RegisterWorker(wrong_worker)
        work = unit(worker_identifier="slot", identifier="work")
        self.assertIsNone(self.scheduler.RegisterWork(work))
        self.assertFalse(self.scheduler._dispatch(wrong_worker))
        self.assertTrue(self.scheduler._dispatch(self.worker))
        self.assertEqual(self.scheduler._histories["work"][0].GetWorkerIdentifier(), "slot")

    def test_worker_affinity_requires_registered_identifier(self):
        work = unit(worker_identifier="missing-slot")
        with self.assertRaises(ValueError):
            self.scheduler.RegisterWork(work)
        self.assertEqual(work.GetWorkUnitState(), Work_Unit_State.Ready)
        self.assertIsNone(work._owner)

    def test_retired_pinned_worker_leaves_work_pending_without_poll_deadline(self):
        work = unit(worker_identifier="slot")
        self.scheduler.RegisterWork(work)
        self.worker._set_state("Retired")
        self.scheduler.UpdateWorker(self.worker)
        self.assertEqual(work.GetWorkUnitState(), Work_Unit_State.Ready)
        self.assertIsNone(self.scheduler._next_wait_timeout())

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

    def test_cancellation_retains_terminal_registration_and_refuses_restart(self):
        work = unit()
        self.scheduler.RegisterWork(work)
        work.Assign__Work_Unit_State(Work_Unit_State.Cancelled)
        self.assertEqual(work.GetWorkUnitState(), Work_Unit_State.Cancelled)
        records = self.scheduler._registrations[work.GetWorkUnitIdentifier()]
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].Get__End_State(), (Work_Unit_State.Cancelled, True))
        with self.assertRaises(ValueError):
            self.scheduler.RegisterWork(work)

    def test_retired_worker_remains_observable_and_cannot_accept_work(self):
        work = unit()
        self.scheduler.RegisterWork(work)
        self.worker._set_state("Retired")
        self.scheduler.UpdateWorker(self.worker)
        self.assertEqual(self.worker.GetWorkerState(), "Retired")
        with self.assertRaises(ValueError):
            self.scheduler.RegisterWork(unit())
        self.assertEqual(work.GetWorkUnitState(), Work_Unit_State.Ready)
        self.worker._set_state("Idle")
        with self.assertRaises(ValueError):
            self.scheduler.UpdateWorker(self.worker)
        self.worker._set_state("Retired")

    def test_minimum_and_capacity_are_validated(self):
        with self.assertRaises(ValueError):
            self.scheduler.RegisterWork(unit(minimum=timedelta(seconds=2)))
        with self.assertRaises(ValueError):
            Manual_Scheduler().RegisterWork(unit())

    def test_history_and_endpoint_references(self):
        work = unit(identifier="work")
        self.scheduler.RegisterWork(work)
        self.scheduler._dispatch(self.worker)
        edge = self.scheduler._histories["work"][0]
        self.assertEqual(edge.GetWorkUnitIdentifier(), "work")
        self.assertEqual(edge.GetWorkerIdentifier(), "slot")
        self.assertTrue(edge.Get__End()[1])
        self.assertNotEqual(edge.GetEdgeIdentifier(), self.scheduler._registrations["work"][0].GetEdgeIdentifier())

    def test_same_subject_reuses_identity_without_a_self_edge(self):
        work = unit(identifier="request")
        self.scheduler.RegisterWork(work)
        worker = Cooperative_Worker("hardware")
        self.scheduler.RegisterWorker(worker)
        self.assertEqual(worker.GetWorkerIdentifier(), "hardware")
        self.assertEqual(self.scheduler._histories["request"], [])

    def test_waiting_cancellation_retains_work_and_ignores_later_signal(self):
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
        work.Assign__Work_Unit_State(Work_Unit_State.Cancelled)
        signal.event.set()
        self.assertEqual(work.GetWorkUnitState(), Work_Unit_State.Cancelled)
        self.assertEqual(seen, ["start"])
        self.assertEqual(self.scheduler._registrations[work.GetWorkUnitIdentifier()][0].Get__End_State(),
                         (Work_Unit_State.Cancelled, True))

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
