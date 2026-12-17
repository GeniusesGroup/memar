# For license and copyright information please see the LEGAL file in the code repository
"""Unit tests for scoped flow transfer and scheduler continuation ownership."""
import importlib
import sys
import unittest
from pathlib import Path

BUDGET_SECONDS = 10
TOP = next(path for path in Path(__file__).resolve().parents if (path / "modules").is_dir())
sys.path.insert(0, str(TOP))

from modules.process.scheduler.tests.support import Manual_Scheduler, register, dispatch, refresh
flow = importlib.import_module("modules.process.control-flow.flow")
from modules.process.scheduler.scheduler import (
    Cooperative_Worker, Generator_Work_Unit, Scheduler, Work_State,
)


class Scope:
    def __init__(self, body):
        self.body = body

    def RunScope(self, context):
        return (yield from self.body(context))


class Handler:
    def __init__(self, body):
        self.body = body

    def Recover(self, context, cause):
        return (yield from self.body(context, cause))


class FlowTests(unittest.TestCase):
    def setUp(self):
        self.scheduler = Manual_Scheduler()
        self.addCleanup(self.scheduler.Close)
        self.worker = Cooperative_Worker("first")
        self.scheduler.RegisterWorker(self.worker)

    def submit(self, body):
        unit = Generator_Work_Unit(body, 4, iter(range(1000)).__next__)
        self.scheduler.RegisterWork(unit)
        return unit

    def step(self, worker=None):
        if worker is not None:
            self.scheduler.RegisterWorker(worker)
        return dispatch(self.scheduler, worker or self.worker, 1)

    def test_recovery_continues_after_boundary(self):
        seen = []
        cause = ValueError("panic")

        def body(context):
            context.Panic(cause)
            seen.append("unreachable")
            yield

        def recover(context, error):
            seen.append(error)
            yield from ()

        def work():
            context = flow.current_flow_context()
            error = yield from context.WithPanicRecovery(Scope(body), Handler(recover))
            seen.append(error)

        execution = self.submit(work)
        self.assertEqual(self.step(), True)
        self.assertEqual(execution.GetWorkState(), Work_State.Completed)
        self.assertEqual(seen, [cause, None])

    def test_ordinary_error_and_handler_error_are_not_panics(self):
        ordinary, handler_error = ValueError("ordinary"), ValueError("handler")
        seen = []

        def fail(context):
            yield from ()
            return ordinary

        def panic(context):
            context.Panic(ordinary)
            yield

        def recover(context, cause):
            seen.append(cause)
            yield from ()
            return handler_error

        def work():
            context = flow.current_flow_context()
            seen.append((yield from context.WithPanicRecovery(Scope(fail), Handler(recover))))
            seen.append((yield from context.WithPanicRecovery(Scope(panic), Handler(recover))))

        self.submit(work)
        self.assertEqual(self.step(), True)
        self.assertEqual(seen, [ordinary, ordinary, handler_error])

    def test_handler_panic_reaches_outer_boundary(self):
        seen = []
        first, second = ValueError("first"), ValueError("second")

        def body(context):
            context.Panic(first)
            yield

        def inner(context, cause):
            seen.append(cause)
            context.Panic(second)
            yield

        def outer(context, cause):
            seen.append(cause)
            yield from ()

        def nested(context):
            return (yield from context.WithPanicRecovery(Scope(body), Handler(inner)))

        def work():
            context = flow.current_flow_context()
            yield from context.WithPanicRecovery(Scope(nested), Handler(outer))

        self.submit(work)
        self.assertEqual(self.step(), True)
        self.assertEqual(seen, [first, second])

    def test_halt_bypasses_recovery(self):
        seen = []

        def body(context):
            context.Halt()
            yield

        def recover(context, cause):
            seen.append(cause)
            yield from ()

        def work():
            context = flow.current_flow_context()
            yield from context.WithPanicRecovery(Scope(body), Handler(recover))

        execution = self.submit(work)
        self.assertEqual(self.step(), True)
        self.assertEqual(execution.GetWorkState(), Work_State.Failed)
        self.assertIsNotNone(execution.GetWorkFailure())
        self.assertEqual(seen, [])

    def test_scope_and_handler_validate_context_before_invocation(self):
        seen = []

        def body(context):
            seen.append("scope")
            yield from ()

        def recover(context, cause):
            seen.append("handler")
            yield from ()

        scope, handler = flow.Flow_Scope(body), flow.Panic_Recovery(recover)
        foreign = flow.Flow_Context()

        def work():
            context = flow.current_flow_context()
            self.assertIsInstance(context.GetFlowExecutionID(), flow.Flow_ExecutionID)
            self.assertIsNot(context.GetFlowExecutionID(), foreign.GetFlowExecutionID())
            self.assertIsInstance((yield from scope.RunScope(foreign)), ValueError)
            self.assertIsInstance((yield from handler.Recover(foreign, ValueError())), ValueError)
            self.assertIsInstance((yield from foreign.WithPanicRecovery(scope, handler)), ValueError)

        execution = self.submit(work)
        self.assertEqual(self.step(), True)
        self.assertEqual(execution.GetWorkState(), Work_State.Completed)
        self.assertEqual(seen, [])

    def test_boundary_follows_execution_across_workers(self):
        seen = []
        cause = ValueError("first")
        other = ValueError("other")
        contexts = []

        def body(context):
            contexts.append(context)
            yield
            context.Panic(cause)

        def recover(context, error):
            seen.append(error)
            yield from ()

        def first():
            context = flow.current_flow_context()
            yield from context.WithPanicRecovery(Scope(body), Handler(recover))

        def second():
            context = flow.current_flow_context()
            self.assertIsNotNone(contexts[0].Panic(other))
            context.Panic(other)
            yield

        one = self.submit(first)
        two = self.submit(second)
        self.assertEqual(self.step(), True)
        self.assertEqual(self.step(), True)
        self.assertEqual(self.step(Cooperative_Worker("second")), True)
        self.assertEqual(one.GetWorkState(), Work_State.Completed)
        self.assertEqual(two.GetWorkState(), Work_State.Failed)
        self.assertIs(two.GetWorkFailure(), other)
        self.assertEqual(seen, [cause])


if __name__ == "__main__":
    unittest.main()
