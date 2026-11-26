import time
import threading
from django.test import TestCase, TransactionTestCase
from django.db import transaction
from signals_app.models import Q1Item, Q2Item, Q3ParentOrder, Q3ChildReceipt
from signals_app.signals import q1_signal_logs, q2_signal_logs, q3_signal_logs

from custom_classes.test_rectangle import TestRectangle


class Question1SynchronousSignalTest(TestCase):

    def setUp(self):
        q1_signal_logs.clear()

    def test_signals_execute_synchronously(self):
        start_time = time.time()
        item = Q1Item.objects.create(name="Sync-Test-Item")
        elapsed_time = time.time() - start_time

        # Caller was blocked for at least 2.0 seconds while receiver slept
        self.assertGreaterEqual(
            elapsed_time,
            2.0,
            f"Expected execution to block for >= 2.0s, but finished in {elapsed_time:.3f}s"
        )
        self.assertEqual(len(q1_signal_logs), 1)
        self.assertTrue(q1_signal_logs[0]["completed"])


class Question2SameThreadSignalTest(TestCase):

    def setUp(self):
        q2_signal_logs.clear()

    def test_signal_runs_in_same_thread_as_caller(self):
        caller_thread_id = threading.get_ident()
        caller_thread_name = threading.current_thread().name

        item = Q2Item.objects.create(name="Thread-Test-Item")

        self.assertEqual(len(q2_signal_logs), 1)
        receiver_thread_id = q2_signal_logs[0]["thread_id"]
        receiver_thread_name = q2_signal_logs[0]["thread_name"]

        self.assertEqual(caller_thread_id, receiver_thread_id)
        self.assertEqual(caller_thread_name, receiver_thread_name)


class Question3SameTransactionSignalTest(TransactionTestCase):

    def setUp(self):
        q3_signal_logs.clear()
        Q3ParentOrder.objects.all().delete()
        Q3ChildReceipt.objects.all().delete()

    def test_signal_rolls_back_with_caller_transaction(self):
        test_order_id = "TX-ROLLBACK-TEST"

        with self.assertRaises(RuntimeError):
            with transaction.atomic():
                Q3ParentOrder.objects.create(order_id=test_order_id)
                self.assertEqual(len(q3_signal_logs), 1)
                self.assertTrue(q3_signal_logs[0]["in_atomic_block"])
                raise RuntimeError("Force Rollback")

        # After rollback, neither the parent nor child receipt should exist in DB
        self.assertEqual(
            Q3ParentOrder.objects.filter(order_id=test_order_id).count(),
            0,
            "Parent order should have been rolled back"
        )
        self.assertEqual(
            Q3ChildReceipt.objects.filter(order_id=test_order_id).count(),
            0,
            "Child receipt from signal should have been rolled back"
        )

    def test_signal_commits_with_caller_transaction(self):
        test_order_id = "TX-COMMIT-TEST"

        with transaction.atomic():
            Q3ParentOrder.objects.create(order_id=test_order_id)

        self.assertEqual(Q3ParentOrder.objects.filter(order_id=test_order_id).count(), 1)
        self.assertEqual(Q3ChildReceipt.objects.filter(order_id=test_order_id).count(), 1)
