# For license and copyright information please see the LEGAL file in the code repository
"""Contracts for work requirements, observation and worker authority."""
import unittest
from datetime import datetime, timezone, timedelta

from modules.process.scheduler.scheduler import (
    Cooperative_Worker, Generator_Work_Unit, Work_State,
)
from modules.process.scheduler.tests.support import Manual_Scheduler


BUDGET_SECONDS = 10


class ContractOwnership(unittest.TestCase):
    def test_bounds_are_observed_without_mutation(self):
        deadline = datetime.now(timezone.utc) + timedelta(minutes=1)
        unit = Generator_Work_Unit(lambda: iter(()), 3, deadline=deadline,
                                   timeout=timedelta(seconds=5))
        self.assertEqual(unit.Get__Deadline(), (deadline, True))
        self.assertEqual(unit.Get__Timeout(), (timedelta(seconds=5), True))
        self.assertFalse(hasattr(unit, "SetDeadline"))
        self.assertFalse(hasattr(unit, "GetSchedulingPolicy"))

    def test_worker_validates_placement_and_scheduler_owns_exclusion(self):
        scheduler = Manual_Scheduler()
        worker = Cooperative_Worker("cpu")
        scheduler.RegisterWorker(worker)
        unit = Generator_Work_Unit(lambda: iter(()), 3, worker_id="cpu", exclusive_id="flow")
        worker.ValidateWork(unit)
        self.assertEqual(unit.Get__ExclusiveResourceIdentifier(), ("flow", True))
        scheduler.RegisterWork(unit)
        self.assertTrue(scheduler._dispatch(worker))
        self.assertEqual(unit.GetWorkState(), Work_State.Completed)
        other = Generator_Work_Unit(lambda: iter(()), 3, worker_id="other")
        with self.assertRaises(ValueError):
            worker.ValidateWork(other)

    def test_identifiers_must_have_stable_values(self):
        class MutableIdentity:
            def __hash__(self):
                return 1

        with self.assertRaises(TypeError):
            Generator_Work_Unit(lambda: iter(()), 3, exclusive_id=MutableIdentity())

    def test_failure_belongs_to_the_observed_state(self):
        scheduler = Manual_Scheduler()
        worker = Cooperative_Worker("cpu")
        scheduler.RegisterWorker(worker)

        def fail():
            raise ValueError("failed")
            yield

        unit = Generator_Work_Unit(fail, 3)
        scheduler.RegisterWork(unit)
        scheduler._dispatch(worker)
        state = unit.GetWorkState()
        self.assertEqual(state, Work_State.Failed)
        error, present = state.Get__Failure()
        self.assertTrue(present)
        self.assertEqual(error.type_name, "ValueError")
        self.assertEqual(error.message, "failed")
        self.assertFalse(hasattr(unit, "GetWorkFailure"))
        self.assertFalse(Work_State.Failed.Get__Failure()[1])


if __name__ == "__main__":
    unittest.main()
