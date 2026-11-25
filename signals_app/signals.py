import time
import threading
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.db import connection
from .models import Q1Item, Q2Item, Q3ParentOrder, Q3ChildReceipt

# Shared dictionaries / logs for programmatic inspection during tests
q1_signal_logs = []
q2_signal_logs = []
q3_signal_logs = []


# ============================================================================
# Question 1: Synchronous vs Asynchronous Proof Signal
# ============================================================================
@receiver(post_save, sender=Q1Item)
def q1_signal_receiver(sender, instance, created, **kwargs):
    if not created:
        return
    print("\n  [SIGNAL RECEIVER - Q1] Signal received!")
    print("  [SIGNAL RECEIVER - Q1] Sleeping for 2 seconds to simulate blocking task...")
    start_time = time.time()
    time.sleep(2)
    end_time = time.time()
    duration = end_time - start_time
    q1_signal_logs.append({
        "instance_name": instance.name,
        "sleep_duration": duration,
        "completed": True,
    })
    print(f"  [SIGNAL RECEIVER - Q1] Finished execution after {duration:.2f}s.")


# ============================================================================
# Question 2: Same Thread vs Different Thread Proof Signal
# ============================================================================
@receiver(post_save, sender=Q2Item)
def q2_signal_receiver(sender, instance, created, **kwargs):
    if not created:
        return
    current_thread_id = threading.get_ident()
    current_thread_name = threading.current_thread().name
    print(f"\n  [SIGNAL RECEIVER - Q2] Received signal for '{instance.name}'")
    print(f"  [SIGNAL RECEIVER - Q2] Thread ID   : {current_thread_id}")
    print(f"  [SIGNAL RECEIVER - Q2] Thread Name : {current_thread_name}")

    q2_signal_logs.append({
        "thread_id": current_thread_id,
        "thread_name": current_thread_name,
    })


# ============================================================================
# Question 3: Same Database Transaction Proof Signal
# ============================================================================
@receiver(post_save, sender=Q3ParentOrder)
def q3_signal_receiver(sender, instance, created, **kwargs):
    if not created:
        return
    in_atomic = connection.in_atomic_block
    print(f"\n  [SIGNAL RECEIVER - Q3] Received signal for Order: {instance.order_id}")
    print(f"  [SIGNAL RECEIVER - Q3] Is receiver inside atomic transaction block? {in_atomic}")
    
    # Create child receipt model inside this same transaction
    receipt = Q3ChildReceipt.objects.create(
        order_id=instance.order_id,
        receipt_code=f"REC-{instance.order_id}-SUCCESS"
    )
    print(f"  [SIGNAL RECEIVER - Q3] Created Q3ChildReceipt (id={receipt.id}, code={receipt.receipt_code})")
    
    q3_signal_logs.append({
        "order_id": instance.order_id,
        "in_atomic_block": in_atomic,
        "receipt_id": receipt.id,
    })
