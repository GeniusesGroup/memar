# For license and copyright information please see the LEGAL file in the code repository
"""Contracts for work requirements, observation and worker authority."""
import unittest
from datetime import datetime, timezone, timedelta

from modules.process.scheduler.scheduler import (
    Cooperative_Worker, Generator_Work_Unit, Work_Unit_State,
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

    def test_worker_can_refuse_unsupported_work(self):
        class Unsupported(Cooperative_Worker):
            def _supports_work(self, unit):
                return False
        unit = Generator_Work_Unit(lambda: iter(()), 3)
        with self.assertRaises(ValueError):
            Unsupported().ValidateWork(unit)

    def test_identifier_requires_an_immutable_value(self):
        class MutableIdentity:
            def __hash__(self):
                return 1
        with self.assertRaises(TypeError):
            Generator_Work_Unit(lambda: iter(()), 3, identifier=MutableIdentity())

    def test_state_only_describes_phase(self):
        self.assertFalse(hasattr(Work_Unit_State.Failed, "Get__Failure"))
        self.assertEqual(Work_Unit_State.Failed, Work_Unit_State("Failed"))

if __name__ == "__main__":
    unittest.main()
