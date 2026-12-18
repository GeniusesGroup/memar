# For license and copyright information please see the LEGAL file in the code repository
"""A concrete work unit for a bound, synchronous callable."""
from modules.process.scheduler.scheduler import Work_Unit_State, Work_Unit


class Callable_Work_Unit(Work_Unit):
    def __init__(self, operation, weight, **requirements):
        if not callable(operation):
            raise TypeError("A bound callable is required")
        super().__init__(weight, **requirements)
        self._operation = operation

    def _resume(self):
        try:
            self._result = self._operation()
            return Work_Unit_State.Completed
        except Exception as error:
            self._failure = error
            return Work_Unit_State.Failed
        finally:
            self._operation = None

    def _local_failure(self):
        return self._failure
