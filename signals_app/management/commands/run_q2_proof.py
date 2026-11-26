import threading
from django.core.management.base import BaseCommand
from signals_app.models import Q2Item
from signals_app.signals import q2_signal_logs


class Command(BaseCommand):
    help = "Demonstrates that Django signals run in the same thread as the caller"

    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING("--- Question 2: Threading Model ---"))
        q2_signal_logs.clear()

        caller_thread_id = threading.get_ident()
        caller_thread_name = threading.current_thread().name
        self.stdout.write(f"Caller Thread   : ID={caller_thread_id}, Name='{caller_thread_name}'")

        self.stdout.write("Saving Q2Item...")
        Q2Item.objects.create(name="demo-thread-item")

        if not q2_signal_logs:
            self.stdout.write(self.style.ERROR("No signal log found."))
            return

        rec_thread_id = q2_signal_logs[-1]["thread_id"]
        rec_thread_name = q2_signal_logs[-1]["thread_name"]
        self.stdout.write(f"Receiver Thread : ID={rec_thread_id}, Name='{rec_thread_name}'")

        if caller_thread_id == rec_thread_id:
            self.stdout.write(self.style.SUCCESS(
                f"Result: Both caller and signal receiver ran on the exact same thread ({caller_thread_id}).\n"
                "This confirms that Django signals execute in the caller's thread."
            ))
        else:
            self.stdout.write(self.style.ERROR("Thread IDs did not match."))
