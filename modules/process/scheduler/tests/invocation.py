# For license and copyright information please see the LEGAL file in the code repository
import sys
import unittest
from pathlib import Path

TOP = next(path for path in Path(__file__).resolve().parents if (path / 'modules').is_dir())
sys.path.insert(0, str(TOP))
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier, Event, Thread

from modules.process.scheduler.primitive.priority_scheduler import PriorityScheduler

from modules.process.scheduler.primitive.invocation import current_weight, invoke_service, service_invocation, use_scheduler
from modules.process.scheduler.primitive.weight import Weight_Normal, Weight_TimeSensitive, Weight_Low


class Service:
    def __init__(self, weight):
        self.weight = weight

    def GetWeight(self):
        return self.weight

    @service_invocation
    def Invoke(self, request):
        return request()

    def HandleIncoming(self, socket, request):
        return self.Invoke(request)


class InvocationTests(unittest.TestCase):
    def test_local_and_incoming_use_service_weight(self):
        service = Service(Weight_TimeSensitive)
        self.assertIsNone(current_weight())
        self.assertEqual(service.Invoke(current_weight), Weight_TimeSensitive)
        self.assertEqual(service.HandleIncoming(None, current_weight), Weight_TimeSensitive)
        self.assertEqual(invoke_service(service, current_weight), Weight_TimeSensitive)
        self.assertIsNone(current_weight())

    def test_nested_and_failed_calls_restore_the_outer_weight(self):
        outer, inner = Service(Weight_Normal), Service(Weight_Low)

        def work():
            self.assertEqual(current_weight(), Weight_Normal)
            with self.assertRaises(RuntimeError):
                inner.Invoke(lambda: (_ for _ in ()).throw(RuntimeError()))
            return current_weight()

        self.assertEqual(outer.Invoke(work), Weight_Normal)
        self.assertIsNone(current_weight())

    def test_concurrent_calls_have_independent_weights(self):
        barrier = Barrier(2)

        def run(weight):
            return Service(weight).Invoke(lambda: (barrier.wait(timeout=3), current_weight())[1])

        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertEqual(list(pool.map(run, (Weight_Normal, Weight_Low))), [Weight_Normal, Weight_Low])

    def test_scheduler_receives_each_weight_once_and_restores_policy(self):
        seen = []

        def schedule(weight, operation):
            seen.append(weight)
            return operation()

        with use_scheduler(schedule):
            self.assertEqual(Service(Weight_Low).Invoke(current_weight), Weight_Low)
            self.assertEqual(invoke_service(Service(Weight_TimeSensitive), current_weight), Weight_TimeSensitive)
            with use_scheduler(lambda weight, operation: operation()):
                Service(Weight_Normal).Invoke(current_weight)
            Service(Weight_Normal).Invoke(current_weight)
        Service(Weight_Low).Invoke(current_weight)
        self.assertEqual(seen, [Weight_Low, Weight_TimeSensitive, Weight_Normal])

    def test_waiting_calls_are_admitted_by_weight_and_equal_weights_are_fifo(self):
        scheduler = PriorityScheduler(max_concurrent=1)
        entered, release = Event(), Event()
        order = []

        def hold():
            entered.set()
            release.wait(timeout=5)

        holder = Thread(target=lambda: scheduler(Weight_Normal, hold))
        holder.start()
        self.assertTrue(entered.wait(timeout=3))
        workers = []
        try:
            for index, weight in enumerate((Weight_Low, Weight_TimeSensitive, Weight_TimeSensitive)):
                worker = Thread(target=lambda i=index, w=weight: scheduler(w, lambda: order.append(i)))
                workers.append(worker)
                worker.start()
                with scheduler._condition:
                    self.assertTrue(scheduler._condition.wait_for(
                        lambda: len(scheduler._queue) == len(workers), timeout=3))
        finally:
            release.set()
            holder.join(timeout=5)
            for worker in workers:
                worker.join(timeout=5)
        self.assertEqual(order, [1, 2, 0])

    def test_nested_calls_share_the_slot_without_deadlock(self):
        scheduler = PriorityScheduler(max_concurrent=1)
        with use_scheduler(scheduler):
            answer = Service(Weight_Normal).Invoke(
                lambda: Service(Weight_TimeSensitive).Invoke(current_weight))
        self.assertEqual(answer, Weight_TimeSensitive)

    def test_invalid_or_missing_weight_never_invokes(self):
        for weight in (None, 0, -1, 256, True):
            with self.assertRaises((TypeError, ValueError)):
                Service(weight).Invoke(lambda: self.fail('unexpected invocation'))
        with self.assertRaises((TypeError, AttributeError)):
            invoke_service(object(), None)
