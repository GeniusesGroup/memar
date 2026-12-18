# For license and copyright information please see the LEGAL file in the code repository
"""Unit expectations for cooperative scheduling and exclusive claims."""
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Event

BUDGET_SECONDS = 10
TOP = next(path for path in Path(__file__).resolve().parents if (path / "modules").is_dir())
sys.path.insert(0, str(TOP))

from modules.process.scheduler.tests.support import Manual_Scheduler, Signal, register, dispatch, refresh

from modules.process.scheduler.scheduler import (
    Cooperative_Worker, Generator_Work_Unit, Scheduler, Work_Unit_State,
)


class Clock:
    def __init__(self):
        self.now = 0

    def __call__(self):
        return self.now

    def advance(self, duration):
        self.now += duration



class SchedulerTests(unittest.TestCase):
    def setUp(self):
        self.clock = Clock()
        self.scheduler = Manual_Scheduler(clock=self.clock)
        self.worker = Cooperative_Worker("cpu")
        self.scheduler.RegisterWorker(self.worker)

    def test_expiry_preserves_progress_and_requeues_by_weight(self):
        seen = []

        def work(name):
            for index in range(2):
                seen.append((name, index))
                self.clock.advance(1)
                yield
            return name

        low = Generator_Work_Unit(lambda: work("low"), 1, self.clock)
        high = Generator_Work_Unit(lambda: work("high"), 5, self.clock)
        self.scheduler.RegisterWork(low)
        self.scheduler.RegisterWork(high)
        dispatch(self.scheduler, self.worker, 1)
        self.assertEqual(high.GetWorkUnitState(), Work_Unit_State.Ready)
        while dispatch(self.scheduler, self.worker, 1):
            pass
        self.assertEqual(seen, [("high", 0), ("high", 1), ("low", 0), ("low", 1)])
        self.assertEqual(high.GetResult(), "high")
        self.assertEqual(low.GetResult(), "low")

    def test_weight_burst_services_lower_bands_in_round_robin_order(self):
        seen = []

        def make_unit(name, weight):
            def work():
                seen.append(name)
                if False:
                    yield
                return name
            unit = Generator_Work_Unit(work, weight)
            self.scheduler.RegisterWork(unit)
            return unit

        for index in range(20):
            make_unit(f"high-{index}", 255)
        make_unit("lower-254", 254)
        make_unit("lower-1", 1)

        for _ in range(22):
            self.assertTrue(self.scheduler._dispatch(self.worker))

        self.assertEqual(seen[:10], [f"high-{index}" for index in range(10)])
        self.assertEqual(seen[10], "lower-254")
        self.assertEqual(seen[11:21], [f"high-{index}" for index in range(10, 20)])
        self.assertEqual(seen[21], "lower-1")

    def test_weight_fairness_survives_highest_band_churn(self):
        def band(weight, sequence):
            return {"weight": weight, "deferred": False, "sequence": sequence}

        scheduler = self.scheduler
        selected = []
        sequence = 0

        # A short-lived top band arrives just before the lower service turn.
        # It must not reset the accumulated higher-band burst indefinitely.
        for _ in range(3):
            for _ in range(9):
                sequence += 1
                selected.append(scheduler._select_work(
                    "cpu", [band(254, sequence), band(1, sequence + 1000)]
                )["weight"])
            sequence += 1
            selected.append(scheduler._select_work(
                "cpu", [band(255, sequence), band(254, sequence + 1000), band(1, sequence + 2000)]
            )["weight"])

        self.assertIn(1, selected)

    def test_wait_signal_before_and_after_registration(self):
        for early in (True, False):
            signal = Signal()
            if early:
                signal.ready.set()

            def work():
                yield signal
                return "done"

            unit = Generator_Work_Unit(work, 4)
            self.scheduler.RegisterWork(unit)
            dispatch(self.scheduler, self.worker, 1)
            self.assertEqual(unit.GetWorkUnitState(), Work_Unit_State.Ready if early else Work_Unit_State.Waiting)
            signal.ready.set()
            with ThreadPoolExecutor(max_workers=4) as pool:
                list(pool.map(lambda _: refresh(self.scheduler, unit.GetWorkUnitIdentifier()), range(8)))
            dispatch(self.scheduler, self.worker, 1)
            self.assertEqual(unit.GetResult(), "done")
            self.assertFalse(dispatch(self.scheduler, self.worker, 1))

    def test_execution_cannot_be_entered_or_reused(self):
        unit = Generator_Work_Unit(lambda: iter([]), 4)
        self.scheduler.RegisterWork(unit)
        with self.assertRaises(ValueError):
            unit.Execute(self.worker)
        with self.assertRaises(ValueError):
            self.worker.Dispatch(unit)
        dispatch(self.scheduler, self.worker, 1)
        with self.assertRaises(ValueError):
            unit.Execute(self.worker)

    def test_worker_failure_quarantines_claim(self):
        class BrokenWorker(Cooperative_Worker):
            def Dispatch(self, unit):
                raise RuntimeError("worker lost")

        worker = BrokenWorker("broken")
        self.scheduler.RegisterWorker(worker)
        unit = Generator_Work_Unit(lambda: iter([]), 4)
        self.scheduler.RegisterWork(unit)
        with self.assertRaises(RuntimeError):
            dispatch(self.scheduler, worker, 1)
        self.assertEqual(unit.GetWorkUnitState(), Work_Unit_State.Indeterminate)
        self.assertFalse(hasattr(self.scheduler, "UnregisterWorker"))
        self.assertFalse(dispatch(self.scheduler, self.worker, 1))

    def test_factory_failure_is_work_failure(self):
        unit = Generator_Work_Unit(lambda: None, 4)
        self.scheduler.RegisterWork(unit)
        dispatch(self.scheduler, self.worker, 1)
        self.assertEqual(unit.GetWorkUnitState(), Work_Unit_State.Failed)
        self.assertIsInstance(unit._failure, TypeError)


if __name__ == "__main__":
    unittest.main()
