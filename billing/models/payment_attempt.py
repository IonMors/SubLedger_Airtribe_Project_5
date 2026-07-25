from decimal import Decimal

from django.db import models

from common.models.base_model import BaseModel
from billing.models.invoice import Invoice


class PaymentStatus(models.TextChoices):
    SUCCESS = "SUCCESS", "Success"
    FAILED = "FAILED", "Failed"


class PaymentAttempt(BaseModel):
    invoice = models.ForeignKey(
        Invoice,
        on_delete=models.PROTECT,
        related_name="payment_attempts",
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00"),
    )

    currency = models.CharField(
        max_length=3,
    )

    status = models.CharField(
        max_length=20,
        choices=PaymentStatus.choices,
    )

    provider_reference = models.CharField(
        max_length=255,
        unique=True,
    )

    failure_reason = models.TextField(
        blank=True,
    )

    class Meta:
        db_table = "payment_attempts"

    def __str__(self):
        return self.provider_reference