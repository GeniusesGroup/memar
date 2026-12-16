# For license and copyright information please see the LEGAL file in the code repository
from enum import Enum


class Execution_State(str, Enum):
    Ready = "ready"
    Assigned = "assigned"
    Running = "running"
    Waiting = "waiting"
    Completed = "completed"
    Failed = "failed"
    Indeterminate = "indeterminate"

    def IsReady(self):
        return self is Execution_State.Ready

    def IsAssigned(self):
        return self is Execution_State.Assigned

    def IsRunning(self):
        return self is Execution_State.Running

    def IsWaiting(self):
        return self is Execution_State.Waiting

    def IsCompleted(self):
        return self is Execution_State.Completed

    def IsFailed(self):
        return self is Execution_State.Failed

    def IsIndeterminate(self):
        return self is Execution_State.Indeterminate
