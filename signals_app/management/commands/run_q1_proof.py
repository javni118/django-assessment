import time
from django.core.management.base import BaseCommand
from signals_app.models import Q1Item
from signals_app.signals import q1_signal_logs


class Command(BaseCommand):
    help = "Conclusive Proof for Question 1: Are Django signals executed synchronously or asynchronously by default?"

    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING("=" * 70))
        self.stdout.write(self.style.MIGRATE_HEADING("QUESTION 1 PROOF: SYNCHRONOUS VS ASYNCHRONOUS EXECUTION"))
        self.stdout.write(self.style.MIGRATE_HEADING("=" * 70))

        self.stdout.write("\nHypothesis:")
        self.stdout.write("  By default, Django signals are executed SYNCHRONOUSLY.")
        self.stdout.write("  When a signal is sent, Django iterates over registered receivers")
        self.stdout.write("  in the current thread and blocks the caller until all receivers finish.\n")

        self.stdout.write("Test Execution Plan:")
        self.stdout.write("  1. The signal receiver contains a 2-second sleep (`time.sleep(2)`).")
        self.stdout.write("  2. Caller records start time before triggering `model.save()`.")
        self.stdout.write("  3. Caller records end time after `model.save()` returns.")
        self.stdout.write("  4. If asynchronous, caller would return immediately (~0.01s).")
        self.stdout.write("     If synchronous, caller will be blocked for >= 2.00s.\n")

        q1_signal_logs.clear()

        self.stdout.write(self.style.WARNING("--> [CALLER] Triggering Q1Item creation now..."))
        caller_start = time.time()
        
        # Trigger model save which fires post_save signal
        item = Q1Item.objects.create(name="Synchronous-Proof-Item")
        
        caller_end = time.time()
        caller_duration = caller_end - caller_start
        self.stdout.write(self.style.WARNING("--> [CALLER] Returned from Q1Item.objects.create()"))

        self.stdout.write("\nResults & Timings:")
        self.stdout.write(f"  Caller Total Execution Time: {caller_duration:.3f} seconds")
        if q1_signal_logs:
            self.stdout.write(f"  Signal Receiver Sleep Time: {q1_signal_logs[-1]['sleep_duration']:.3f} seconds")

        self.stdout.write("\n" + self.style.SUCCESS("-" * 70))
        if caller_duration >= 2.0:
            self.stdout.write(self.style.SUCCESS(
                f"CONCLUSION: PROVEN SYNCHRONOUS!\n"
                f"The caller waited {caller_duration:.3f} seconds for the signal receiver to finish.\n"
                f"This conclusively proves that Django signals execute SYNCHRONOUSLY by default."
            ))
        else:
            self.stdout.write(self.style.ERROR("Unexpected: Caller did not block."))
        self.stdout.write(self.style.SUCCESS("-" * 70) + "\n")
