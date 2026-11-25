from django.db import models


class Q1Item(models.Model):
    """Model used to prove synchronous execution of Django signals."""
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Q1Item: {self.name}"


class Q2Item(models.Model):
    """Model used to prove same-thread execution of Django signals."""
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Q2Item: {self.name}"


class Q3ParentOrder(models.Model):
    """Parent model saved in caller transaction."""
    order_id = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Q3ParentOrder: {self.order_id}"


class Q3ChildReceipt(models.Model):
    """Child model created by signal receiver inside caller's transaction."""
    order_id = models.CharField(max_length=100)
    receipt_code = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Q3ChildReceipt for {self.order_id}"
