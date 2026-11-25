import threading
from django.core.management.base import BaseCommand
from signals_app.models import Q2Item
from signals_app.signals import q2_signal_logs


class Command(BaseCommand):
    help = "Conclusive Proof for Question 2: Do Django signals run in the same thread as the caller?"

    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING("=" * 70))
        self.stdout.write(self.style.MIGRATE_HEADING("QUESTION 2 PROOF: SAME THREAD EXECUTION"))
        self.stdout.write(self.style.MIGRATE_HEADING("=" * 70))

        self.stdout.write("\nHypothesis:")
        self.stdout.write("  By default, Django signals execute in the EXACT SAME THREAD as the caller.")
        self.stdout.write("  They do not spawn background worker threads unless explicitly managed.\n")

        self.stdout.write("Test Execution Plan:")
        self.stdout.write("  1. Caller inspects `threading.get_ident()` and `threading.current_thread().name`.")
        self.stdout.write("  2. Signal receiver inspects `threading.get_ident()` and `threading.current_thread().name`.")
        self.stdout.write("  3. Compare both values. If identical, same thread is conclusively proven.\n")

        q2_signal_logs.clear()

        caller_thread_id = threading.get_ident()
        caller_thread_name = threading.current_thread().name

        self.stdout.write(self.style.WARNING(f"--> [CALLER] Thread ID   : {caller_thread_id}"))
        self.stdout.write(self.style.WARNING(f"--> [CALLER] Thread Name : {caller_thread_name}"))
        self.stdout.write(self.style.WARNING("--> [CALLER] Triggering Q2Item.objects.create()..."))

        # Trigger model save
        item = Q2Item.objects.create(name="Thread-Proof-Item")

        self.stdout.write(self.style.WARNING("--> [CALLER] Model save complete."))

        if not q2_signal_logs:
            self.stdout.write(self.style.ERROR("Error: Signal receiver was not triggered."))
            return

        receiver_thread_id = q2_signal_logs[-1]["thread_id"]
        receiver_thread_name = q2_signal_logs[-1]["thread_name"]

        self.stdout.write("\nComparison:")
        self.stdout.write(f"  Caller Thread ID   : {caller_thread_id}")
        self.stdout.write(f"  Receiver Thread ID : {receiver_thread_id}")
        self.stdout.write(f"  IDs Match?         : {caller_thread_id == receiver_thread_id}")

        self.stdout.write(f"  Caller Thread Name : {caller_thread_name}")
        self.stdout.write(f"  Receiver Thread Name: {receiver_thread_name}")
        self.stdout.write(f"  Names Match?       : {caller_thread_name == receiver_thread_name}")

        self.stdout.write("\n" + self.style.SUCCESS("-" * 70))
        if caller_thread_id == receiver_thread_id and caller_thread_name == receiver_thread_name:
            self.stdout.write(self.style.SUCCESS(
                f"CONCLUSION: PROVEN SAME THREAD!\n"
                f"Both caller and signal receiver executed on Thread ID {caller_thread_id} ('{caller_thread_name}').\n"
                f"This conclusively proves that Django signals run in the same thread as the caller."
            ))
        else:
            self.stdout.write(self.style.ERROR("Unexpected: Threads did not match."))
        self.stdout.write(self.style.SUCCESS("-" * 70) + "\n")
