# For license and copyright information please see the LEGAL file in the code repository
"""Unit expectations for resumable work, resource ownership and observation."""
import sys
import unittest
from pathlib import Path
from threading import Event, Thread

BUDGET_SECONDS = 10
TOP = next(path for path in Path(__file__).resolve().parents if (path / "modules").is_dir())
sys.path.insert(0, str(TOP))


from modules.process.scheduler.tests.support import Manual_Scheduler, Signal, register, dispatch, refresh

from modules.process.scheduler.scheduler import (
    Scheduler, Work_Unit, Generator_Work_Unit, Cooperative_Worker,
    Work_Unit_State,
)



class WorkTests(unittest.TestCase):
    def setUp(self):
        self.scheduler = Manual_Scheduler()
        self.cpu = Cooperative_Worker("cpu-0")
        self.other = Cooperative_Worker("gpu-0")
        for worker in (self.cpu, self.other):
            self.scheduler.RegisterWorker(worker)

    def test_registration_is_single_owner_and_submission_is_single_use(self):
        unit = Generator_Work_Unit(lambda: iter([None]), 5)
        self.scheduler.RegisterWork(unit)
        self.assertEqual(unit.GetWorkUnitState(), Work_Unit_State.Ready)
        with self.assertRaises(ValueError):
            self.scheduler.RegisterWork(unit)
        with self.assertRaises(ValueError):
            Manual_Scheduler().RegisterWork(unit)
        self.assertTrue(dispatch(self.scheduler, self.cpu, 1))
        self.assertEqual(unit.GetWorkUnitState(), Work_Unit_State.Completed)

    def test_wait_is_latched_and_resumes_once(self):
        signal = Signal()
        signal.event.set()
        seen = []

        def work():
            seen.append(1)
            yield signal
            seen.append(2)
            return 42

        unit = Generator_Work_Unit(work, 4)
        self.scheduler.RegisterWork(unit)
        dispatch(self.scheduler, self.cpu, 1)
        self.assertEqual(unit.GetWorkUnitState(), Work_Unit_State.Ready)
        refresh(self.scheduler, unit.GetWorkUnitIdentifier())
        refresh(self.scheduler, unit.GetWorkUnitIdentifier())
        dispatch(self.scheduler, self.other, 1)
        self.assertEqual(seen, [1, 2])
        self.assertEqual(unit.GetResult(), 42)
        self.assertFalse(dispatch(self.scheduler, self.cpu, 1))

    def test_observation_is_bounded_and_stale_cursors_are_rejected(self):
        units = [Generator_Work_Unit(lambda: iter([]), 4) for _ in range(3)]
        for unit in units:
            self.scheduler.RegisterWork(unit)
        page = self.scheduler._list_work_units_by_state(Work_Unit_State.Ready, 2)
        self.assertEqual(len(page.ids), 2)
        self.assertIsNotNone(page.cursor)
        dispatch(self.scheduler, self.cpu, 1)
        with self.assertRaises(ValueError):
            self.scheduler._list_work_units_by_state(Work_Unit_State.Ready, 2, page.cursor)
        self.assertEqual(self.scheduler._read_worker("cpu-0")[0], "cpu-0")
        self.assertEqual(len(self.scheduler._list_workers_by_state("Idle", 2).ids), 2)

    def test_failure_is_observable(self):
        def work():
            raise ValueError("failed")
            yield

        unit = Generator_Work_Unit(work, 4)
        self.scheduler.RegisterWork(unit)
        dispatch(self.scheduler, self.cpu, 1)
        self.assertEqual(unit.GetWorkUnitState(), Work_Unit_State.Failed)
        self.assertIsInstance(unit._failure, ValueError)

    def test_weight_orders_eligible_work(self):
        first = Generator_Work_Unit(lambda: iter([]), 255)
        second = Generator_Work_Unit(lambda: iter([]), 1)
        self.scheduler.RegisterWork(first)
        self.scheduler.RegisterWork(second)
        dispatch(self.scheduler, self.cpu, 1)
        self.assertEqual(first.GetWorkUnitState(), Work_Unit_State.Completed)
        self.assertEqual(second.GetWorkUnitState(), Work_Unit_State.Ready)


if __name__ == "__main__":
    unittest.main()
