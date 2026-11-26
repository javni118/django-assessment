import time
from django.core.management.base import BaseCommand
from signals_app.models import Q1Item


class Command(BaseCommand):
    help = "Demonstrates that Django signals execute synchronously by default"

    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING("--- Question 1: Synchronous vs Asynchronous ---"))
        self.stdout.write("Creating Q1Item instance (receiver will sleep for 2 seconds)...")

        start_time = time.time()
        Q1Item.objects.create(name="demo-sync-item")
        elapsed = time.time() - start_time

        self.stdout.write(f"Caller resumed. Total elapsed time: {elapsed:.2f}s")
        if elapsed >= 2.0:
            self.stdout.write(self.style.SUCCESS(
                f"Result: The caller was blocked for {elapsed:.2f}s while the receiver finished.\n"
                "This confirms that Django signals execute synchronously by default."
            ))
        else:
            self.stdout.write(self.style.ERROR("Execution was not blocked."))
