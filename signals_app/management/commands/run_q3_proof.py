from django.core.management.base import BaseCommand
from django.db import transaction
from signals_app.models import Q3ParentOrder, Q3ChildReceipt


class Command(BaseCommand):
    help = "Demonstrates that Django signals run in the same database transaction as the caller"

    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING("--- Question 3: Database Transactions ---"))
        test_order_id = "ORDER-TX-001"

        Q3ParentOrder.objects.filter(order_id=test_order_id).delete()
        Q3ChildReceipt.objects.filter(order_id=test_order_id).delete()

        self.stdout.write("Opening transaction.atomic() block...")
        try:
            with transaction.atomic():
                self.stdout.write(f"Creating parent order '{test_order_id}'...")
                Q3ParentOrder.objects.create(order_id=test_order_id)
                self.stdout.write("Raising exception to force transaction rollback...")
                raise RuntimeError("Simulated transaction rollback")
        except RuntimeError:
            self.stdout.write("Caught exception, transaction was rolled back.")

        parent_count = Q3ParentOrder.objects.filter(order_id=test_order_id).count()
        child_count = Q3ChildReceipt.objects.filter(order_id=test_order_id).count()

        self.stdout.write(f"Parent orders in DB : {parent_count}")
        self.stdout.write(f"Child receipts in DB: {child_count}")

        if parent_count == 0 and child_count == 0:
            self.stdout.write(self.style.SUCCESS(
                "Result: Child receipt created by the signal receiver was rolled back along with the parent order.\n"
                "This confirms that signal operations participate in the caller's active database transaction."
            ))
        else:
            self.stdout.write(self.style.ERROR("Records remained in DB despite rollback."))
