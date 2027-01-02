
import uuid

from django.db import models
from apps.orders.models import Order


class PaymentStatus(models.TextChoices):
    PENDING = 'PENDING', 'Pending'
    SUCCESS = 'SUCCESS', 'Success'
    FAILED = 'FAILED', 'Failed'
    REFUNDED = 'REFUNDED', 'Refunded'


class PaymentMethod(models.TextChoices):
    RAZORPAY = 'RAZORPAY', 'Razorpay'
    UPI = 'UPI', 'UPI'
    CARD = 'CARD', 'Card'
    COD = 'COD', 'Cash on Delivery'


class Payment(models.Model):
    id = models.UUIDField(
        default=uuid.uuid4,
        primary_key=True,
        editable=False
    )

    order = models.OneToOneField(
        Order,
        on_delete=models.CASCADE,
        related_name='payment'
    )

    payment_method = models.CharField(
        max_length=15,
        choices=PaymentMethod.choices,
        default=PaymentMethod.RAZORPAY
    )

    razorpay_order_id = models.CharField(
        max_length=100,
        unique=True,
        null=True,
        blank=True
    )

    transaction_id = models.CharField(
        max_length=100,
        unique=True,
        null=True,
        blank=True
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    status = models.CharField(
        max_length=10,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.order.order_number} - {self.status}"

class PaymentAttempt(models.Model):
    id = models.UUIDField(
        default=uuid.uuid4 , 
        primary_key=True ,
        editable=False
    )
    payment = models.ForeignKey(
        Payment , 
        on_delete=models.CASCADE,
        related_name= 'attempts'   
    )
    razorpay_order_id = models.CharField(max_length=100 , unique=True)
    transaction_id = models.CharField(
        max_length=100 , unique=True , blank=True, null=True
    )
    amount = models.DecimalField(max_digits=10 , decimal_places=2)
    status = models.CharField(max_length=10 , choices=PaymentStatus.choices , default=PaymentStatus.PENDING)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return (
            f"{self.payment.order.order_number} - "
            f"{self.status}"
        )

