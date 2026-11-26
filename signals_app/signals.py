import time
import threading
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.db import connection
from .models import Q1Item, Q2Item, Q3ParentOrder, Q3ChildReceipt

# In-memory logs for test verification
q1_signal_logs = []
q2_signal_logs = []
q3_signal_logs = []


# Question 1: Signal receiver that simulates a slow/blocking task
@receiver(post_save, sender=Q1Item)
def q1_signal_receiver(sender, instance, created, **kwargs):
    if not created:
        return
    print(f"  [Signal Q1] Received for '{instance.name}', sleeping 2s...")
    start_time = time.time()
    time.sleep(2)
    duration = time.time() - start_time
    q1_signal_logs.append({
        "instance_name": instance.name,
        "sleep_duration": duration,
        "completed": True,
    })
    print(f"  [Signal Q1] Done sleeping ({duration:.2f}s).")


# Question 2: Signal receiver capturing thread information
@receiver(post_save, sender=Q2Item)
def q2_signal_receiver(sender, instance, created, **kwargs):
    if not created:
        return
    t_id = threading.get_ident()
    t_name = threading.current_thread().name
    print(f"  [Signal Q2] Received for '{instance.name}' on Thread ID: {t_id} ({t_name})")

    q2_signal_logs.append({
        "thread_id": t_id,
        "thread_name": t_name,
    })


# Question 3: Signal receiver performing database write within transaction
@receiver(post_save, sender=Q3ParentOrder)
def q3_signal_receiver(sender, instance, created, **kwargs):
    if not created:
        return
    in_atomic = connection.in_atomic_block
    print(f"  [Signal Q3] Order '{instance.order_id}' created. in_atomic_block={in_atomic}")
    
    receipt = Q3ChildReceipt.objects.create(
        order_id=instance.order_id,
        receipt_code=f"REC-{instance.order_id}"
    )
    print(f"  [Signal Q3] Created child receipt: {receipt.receipt_code}")
    
    q3_signal_logs.append({
        "order_id": instance.order_id,
        "in_atomic_block": in_atomic,
        "receipt_id": receipt.id,
    })
