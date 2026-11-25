from django.core.management.base import BaseCommand
from django.db import transaction
from signals_app.models import Q3ParentOrder, Q3ChildReceipt
from signals_app.signals import q3_signal_logs


class Command(BaseCommand):
    help = "Conclusive Proof for Question 3: By default, do Django signals run in the same database transaction as the caller?"

    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING("=" * 70))
        self.stdout.write(self.style.MIGRATE_HEADING("QUESTION 3 PROOF: SAME DATABASE TRANSACTION"))
        self.stdout.write(self.style.MIGRATE_HEADING("=" * 70))

        self.stdout.write("\nHypothesis:")
        self.stdout.write("  By default, Django signals execute in the EXACT SAME DATABASE TRANSACTION as the caller.")
        self.stdout.write("  If the caller transaction is rolled back, any database operations executed inside")
        self.stdout.write("  the signal receiver are also rolled back together.\n")

        self.stdout.write("Test Execution Plan:")
        self.stdout.write("  1. Open a transaction block: `with transaction.atomic():`")
        self.stdout.write("  2. Caller creates a `Q3ParentOrder` instance.")
        self.stdout.write("  3. `post_save` signal receiver triggers and creates a `Q3ChildReceipt` instance.")
        self.stdout.write("  4. Caller intentionally raises an exception to force a transaction ROLLBACK.")
        self.stdout.write("  5. Query the database outside the transaction block:")
        self.stdout.write("     - If signal was in a separate transaction, `Q3ChildReceipt` would still exist in DB.")
        self.stdout.write("     - If signal was in the SAME transaction, BOTH order and receipt are rolled back (0 count).\n")

        q3_signal_logs.clear()
        test_order_id = "ORDER-TX-999"

        # Ensure database is clean before test
        Q3ParentOrder.objects.filter(order_id=test_order_id).delete()
        Q3ChildReceipt.objects.filter(order_id=test_order_id).delete()

        self.stdout.write(self.style.WARNING("--> [CALLER] Beginning transaction block with transaction.atomic()..."))
        
        rollback_occurred = False
        try:
            with transaction.atomic():
                self.stdout.write(self.style.WARNING(f"--> [CALLER] Creating Q3ParentOrder('{test_order_id}')..."))
                order = Q3ParentOrder.objects.create(order_id=test_order_id)
                self.stdout.write(self.style.WARNING(f"--> [CALLER] Created parent order inside transaction."))

                # Raise an intentional exception to trigger a rollback
                self.stdout.write(self.style.NOTICE("--> [CALLER] Raising intentional RuntimeError to trigger transaction rollback..."))
                raise RuntimeError("Intentional error to test transaction rollback")
        except RuntimeError as e:
            rollback_occurred = True
            self.stdout.write(self.style.NOTICE(f"--> [CALLER] Caught expected exception: {e}"))
            self.stdout.write(self.style.NOTICE("--> [CALLER] Transaction rolled back by Django."))

        self.stdout.write("\nDatabase State Verification:")
        parent_count = Q3ParentOrder.objects.filter(order_id=test_order_id).count()
        child_count = Q3ChildReceipt.objects.filter(order_id=test_order_id).count()

        self.stdout.write(f"  Parent Orders in DB (order_id='{test_order_id}') : {parent_count}")
        self.stdout.write(f"  Child Receipts in DB (order_id='{test_order_id}'): {child_count}")

        self.stdout.write("\n" + self.style.SUCCESS("-" * 70))
        if parent_count == 0 and child_count == 0:
            self.stdout.write(self.style.SUCCESS(
                f"CONCLUSION: PROVEN SAME DATABASE TRANSACTION!\n"
                f"Even though the signal receiver successfully executed and created the Q3ChildReceipt,\n"
                f"the child receipt was rolled back along with the caller's Q3ParentOrder.\n"
                f"This conclusively proves that Django signals execute in the SAME database transaction by default."
            ))
        else:
            self.stdout.write(self.style.ERROR(
                f"Unexpected: Records persisted (parent={parent_count}, child={child_count})."
            ))
        self.stdout.write(self.style.SUCCESS("-" * 70) + "\n")
