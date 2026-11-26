# Django Signals & Custom Classes Assignment

This repository contains solutions for the Django Signals assessment and the custom iterable `Rectangle` class. The project is organized as a standard Django application with management commands and test suites to demonstrate each concept.

---

## Project Structure

```text
django_assessment/
├── manage.py
├── requirements.txt
├── README.md
├── django_assessment/          # Project settings & configuration
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── signals_app/                # Django app for Signals questions
│   ├── models.py               # Models triggering post_save signals
│   ├── signals.py              # Signal receivers for Q1, Q2, and Q3
│   ├── tests.py                # Test cases for signals & rectangle
│   └── management/commands/    # CLI commands demonstrating each proof
│       ├── run_q1_proof.py
│       ├── run_q2_proof.py
│       └── run_q3_proof.py
└── custom_classes/             # Custom Rectangle class implementation
    ├── rectangle.py
    └── test_rectangle.py       # unittest test cases
```

---

## 1. Django Signals

### Question 1: Are Django signals executed synchronously or asynchronously by default?

**Answer:** Synchronously.

When a signal is fired (e.g. during `save()`), Django loops through all connected receiver functions in the same execution flow and runs them one by one. The caller waits until all receivers have finished before continuing.

**Proof in code:**
In `signals_app/signals.py`, the receiver puts the thread to sleep for 2 seconds:
```python
@receiver(post_save, sender=Q1Item)
def q1_signal_receiver(sender, instance, created, **kwargs):
    if not created:
        return
    print(f"  [Signal Q1] Received for '{instance.name}', sleeping 2s...")
    time.sleep(2)
```

In the caller (`signals_app/management/commands/run_q1_proof.py`):
```python
start_time = time.time()
Q1Item.objects.create(name="demo-sync-item")
elapsed = time.time() - start_time

print(f"Total elapsed time: {elapsed:.2f}s")
# Output: ~2.05s
```
Because the caller waited for the full duration of the receiver's sleep instead of continuing immediately, this demonstrates that Django signals are synchronous by default.

---

### Question 2: Do Django signals run in the same thread as the caller?

**Answer:** Yes, they run in the exact same thread.

Django's dispatcher calls receiver functions directly within the current call stack rather than creating background worker threads.

**Proof in code:**
In `signals_app/signals.py`:
```python
@receiver(post_save, sender=Q2Item)
def q2_signal_receiver(sender, instance, created, **kwargs):
    if not created:
        return
    t_id = threading.get_ident()
    t_name = threading.current_thread().name
    print(f"  [Signal Q2] Thread ID: {t_id} ({t_name})")
```

In the caller (`signals_app/management/commands/run_q2_proof.py`):
```python
caller_thread_id = threading.get_ident()
caller_thread_name = threading.current_thread().name
print(f"Caller Thread: ID={caller_thread_id}, Name='{caller_thread_name}'")

Q2Item.objects.create(name="demo-thread-item")
```
Both print statements report identical thread identifiers and thread names (e.g., `MainThread`), confirming that execution stays within the caller's thread.

---

### Question 3: By default, do Django signals run in the same database transaction as the caller?

**Answer:** Yes, by default signals run in the same database transaction as the caller.

Django signals execute synchronously within the caller's execution flow. When the caller is inside a `transaction.atomic()` block, database operations performed by the signal receiver using the same database connection participate in that transaction. If the transaction rolls back, those operations are rolled back too.

*(Note: Signals do not manage transactions independently; rather, because they run synchronously on the caller's thread and share the active database connection, any receiver operations naturally inherit the caller's open transaction block unless explicitly handled otherwise, e.g., via `transaction.on_commit()`.)*

**Proof in code:**
In `signals_app/signals.py`, the signal receiver creates a child receipt whenever a parent order is created:
```python
@receiver(post_save, sender=Q3ParentOrder)
def q3_signal_receiver(sender, instance, created, **kwargs):
    if not created:
        return
    Q3ChildReceipt.objects.create(
        order_id=instance.order_id,
        receipt_code=f"REC-{instance.order_id}"
    )
```

In the caller (`signals_app/management/commands/run_q3_proof.py`):
```python
try:
    with transaction.atomic():
        # Creates order, triggering signal which creates receipt
        Q3ParentOrder.objects.create(order_id="ORDER-TX-001")
        # Force a rollback
        raise RuntimeError("Simulated transaction rollback")
except RuntimeError:
    pass

# Verify DB state outside transaction
print("Parent orders count:", Q3ParentOrder.objects.filter(order_id="ORDER-TX-001").count())
print("Child receipts count:", Q3ChildReceipt.objects.filter(order_id="ORDER-TX-001").count())
```
**Output:**
```text
Parent orders count: 0
Child receipts count: 0
```
Because the child record created inside the signal handler was rolled back along with the parent record, this confirms that the signal ran within the caller's transaction.

---

## 2. Custom Classes in Python

### Implementation (`custom_classes/rectangle.py`)

A `Rectangle` class that requires integer dimensions and supports iteration yielding length and width dictionaries:

```python
class Rectangle:
    def __init__(self, length: int, width: int):
        if type(length) is not int or type(width) is not int:
            raise TypeError("Both length and width must be integers.")

        self.length = length
        self.width = width

    def __iter__(self):
        yield {'length': self.length}
        yield {'width': self.width}

    def __repr__(self):
        return f"Rectangle(length={self.length}, width={self.width})"

    def __eq__(self, other):
        if not isinstance(other, Rectangle):
            return False
        return self.length == other.length and self.width == other.width
```

### Usage:
```python
rect = Rectangle(10, 5)

for item in rect:
    print(item)

# Output:
# {'length': 10}
# {'width': 5}
```

---

## 3. Running Proofs & Tests

### Quick Verification via Management Commands
```bash
# Question 1: Synchronous timing
python manage.py run_q1_proof

# Question 2: Thread comparison
python manage.py run_q2_proof

# Question 3: Transaction rollback
python manage.py run_q3_proof
```

### Running Test Suite
All test cases for both Django signals and the Rectangle class can be run with:

```bash
python manage.py test
```

Or run the Rectangle unit tests directly:

```bash
python -m unittest custom_classes/test_rectangle.py
```
