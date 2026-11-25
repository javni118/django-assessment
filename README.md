# Django Signals & Custom Python Classes Assessment

This repository contains the complete, production-structured solution for the technical assessment on **Django Signals** and **Custom Classes in Python**.

Per the instructions:
> *"Please submit the solutions in a Django Project format, standalone solutions in a python file format will not be accepted."*

---

## Project Structure Overview

```text
django_assessment/
│
├── manage.py
├── requirements.txt
├── README.md
│
├── django_assessment/                # Core Django project settings
│   ├── __init__.py
│   ├── settings.py                   # Registered signals_app
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
│
├── signals_app/                       # App answering Questions 1, 2, and 3
│   ├── __init__.py
│   ├── apps.py                       # Connects signals on app ready
│   ├── models.py                     # Q1Item, Q2Item, Q3ParentOrder, Q3ChildReceipt
│   ├── signals.py                    # Receivers demonstrating Q1, Q2, and Q3 proofs
│   ├── tests.py                      # Automated test suite (runs Signals + Rectangle tests)
│   └── management/
│       └── commands/                 # Dedicated CLI commands for conclusive proofs
│           ├── run_q1_proof.py       # Proof for Synchronous execution
│           ├── run_q2_proof.py       # Proof for Same Thread execution
│           └── run_q3_proof.py       # Proof for Same DB Transaction execution
│
└── custom_classes/                   # Topic: Custom Classes in Python
    ├── __init__.py
    ├── rectangle.py                  # Rectangle iterable class implementation
    └── test_rectangle.py             # Unittest suite compatible with standalone & Django
```

---

## Topic 1: Django Signals

### Question 1: By default, are Django signals executed synchronously or asynchronously?

#### Answer:
By default, **Django signals are executed SYNCHRONOUSLY**.

#### Theoretical Explanation:
When a signal is dispatched via `Signal.send()` or `Signal.send_robust()` (such as during `model.save()`), Django iterates through all connected receiver functions sequentially in the caller's execution thread. The caller execution is **blocked** until every signal receiver has finished executing. 

Django does not offload signals to background queues (like Celery) or background threads unless explicitly programmed to do so.

#### Conclusive Code Proof:
In `signals_app/signals.py`, the receiver simulates a 2-second blocking operation:
```python
@receiver(post_save, sender=Q1Item)
def q1_signal_receiver(sender, instance, created, **kwargs):
    if not created:
        return
    time.sleep(2)  # Simulates a slow blocking task
```

In the caller (`signals_app/management/commands/run_q1_proof.py`):
```python
start_time = time.time()
Q1Item.objects.create(name="Synchronous-Proof-Item")
elapsed_time = time.time() - start_time

print(f"Caller elapsed time: {elapsed_time:.3f}s")
# Output: Caller elapsed time: ~2.05s
```
**Conclusion:** If signals were asynchronous, the caller would return immediately (~0.01s) while the signal processed in the background. Because the caller paused for the full 2 seconds, synchronous execution is conclusively proven.

---

### Question 2: Do Django signals run in the same thread as the caller?

#### Answer:
**YES, Django signals run in the EXACT SAME THREAD as the caller.**

#### Theoretical Explanation:
When `send()` is invoked, Django does not spawn a new thread. It directly executes receiver functions in the current call stack. Therefore, inspecting Python's thread identifier (`threading.get_ident()`) and thread name in both the caller and the receiver yields identical values.

#### Conclusive Code Proof:
In `signals_app/signals.py`:
```python
@receiver(post_save, sender=Q2Item)
def q2_signal_receiver(sender, instance, created, **kwargs):
    print(f"Receiver Thread ID: {threading.get_ident()}")
    print(f"Receiver Thread Name: {threading.current_thread().name}")
```

In the caller (`signals_app/management/commands/run_q2_proof.py`):
```python
caller_thread_id = threading.get_ident()
caller_thread_name = threading.current_thread().name

print(f"Caller Thread ID: {caller_thread_id}")
print(f"Caller Thread Name: {caller_thread_name}")

Q2Item.objects.create(name="Thread-Proof-Item")
```
**Observed Output:**
```text
Caller Thread ID   : 3540 | Thread Name : MainThread
Receiver Thread ID : 3540 | Thread Name : MainThread
IDs Match?         : True
```
**Conclusion:** Both caller and receiver share the exact same thread identifier and thread name.

---

### Question 3: By default, do Django signals run in the same database transaction as the caller?

#### Answer:
**YES, by default Django signals run in the SAME DATABASE TRANSACTION as the caller.**

#### Theoretical Explanation:
When a model is saved inside a transaction block (e.g., `with transaction.atomic():`), Django executes the model write and then immediately triggers the `post_save` signal before committing the transaction. Any database operations executed inside the signal receiver take place within the same atomic transaction. 

If an exception occurs in the caller after the signal runs, or if the transaction is rolled back, **both the caller's changes and the signal receiver's database changes are rolled back together**.

#### Conclusive Code Proof:
In `signals_app/signals.py`, when a `Q3ParentOrder` is saved, the receiver creates a `Q3ChildReceipt`:
```python
@receiver(post_save, sender=Q3ParentOrder)
def q3_signal_receiver(sender, instance, created, **kwargs):
    # connection.in_atomic_block is True
    Q3ChildReceipt.objects.create(
        order_id=instance.order_id,
        receipt_code=f"REC-{instance.order_id}-SUCCESS"
    )
```

In the caller (`signals_app/management/commands/run_q3_proof.py`):
```python
try:
    with transaction.atomic():
        # Step 1: Caller creates order (signal creates child receipt)
        Q3ParentOrder.objects.create(order_id="ORDER-TX-999")
        # Step 2: Trigger intentional rollback
        raise RuntimeError("Rollback transaction")
except RuntimeError:
    pass

# Step 3: Verify database state outside the transaction block
assert Q3ParentOrder.objects.filter(order_id="ORDER-TX-999").count() == 0
assert Q3ChildReceipt.objects.filter(order_id="ORDER-TX-999").count() == 0
```
**Observed Output:**
```text
Parent Orders in DB : 0
Child Receipts in DB: 0
```
**Conclusion:** Even though the signal receiver successfully executed and created the child receipt, both the order and receipt were rolled back together when the caller transaction aborted. This proves they run in the exact same database transaction by default.

---

## Topic 2: Custom Classes in Python

### Problem Statement
Create a `Rectangle` class with the following requirements:
1. Requires `length: int` and `width: int` to be initialized.
2. An instance of `Rectangle` can be iterated over.
3. Iteration order & format:
   - First item: `{'length': <VALUE_OF_LENGTH>}`
   - Second item: `{'width': <VALUE_OF_WIDTH>}`

### Implementation (`custom_classes/rectangle.py`)
```python
class Rectangle:
    """
    A custom Rectangle class that requires integer length and width,
    and supports iteration yielding length and width in dictionary format.
    """

    def __init__(self, length: int, width: int):
        # Strict integer check (prevents bool which is a subclass of int)
        if not isinstance(length, int) or isinstance(length, bool):
            raise TypeError(f"length must be an integer, got {type(length).__name__}")
        if not isinstance(width, int) or isinstance(width, bool):
            raise TypeError(f"width must be an integer, got {type(width).__name__}")
        if length <= 0 or width <= 0:
            raise ValueError("length and width must be positive integers")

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

### Usage Example:
```python
rect = Rectangle(10, 5)

for dimension in rect:
    print(dimension)

# Output:
# {'length': 10}
# {'width': 5}
```

---

## How to Run & Verify Everything

### 1. Run Interactive CLI Proofs
Each question has a dedicated Django management command providing colored, formatted terminal output with step-by-step verification:

```bash
# Question 1: Synchronous vs Asynchronous Proof
python manage.py run_q1_proof

# Question 2: Same Thread Execution Proof
python manage.py run_q2_proof

# Question 3: Same Database Transaction Proof
python manage.py run_q3_proof
```

### 2. Run Automated Test Suite
You can verify the entire project (all 3 signal proofs + Rectangle class unit tests) in one unified command:

```bash
python manage.py test
```

### 3. Run Custom Class Unit Tests Independently
`custom_classes/test_rectangle.py` is written with Python's standard `unittest` library and can also be run directly:

```bash
python -m unittest custom_classes/test_rectangle.py
```
