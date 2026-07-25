from django.db import models

from common.models.base_model import BaseModel
from customers.models.customer import Customer
from billing.models.invoice import Invoice


class LedgerEvent(models.TextChoices):
    INVOICE_CREATED = "INVOICE_CREATED", "Invoice Created"
    PAYMENT_SUCCESS = "PAYMENT_SUCCESS", "Payment Success"
    PAYMENT_FAILURE = "PAYMENT_FAILURE", "Payment Failure"


class LedgerEntry(BaseModel):
    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name="ledger_entries",
    )

    invoice = models.ForeignKey(
        Invoice,
        on_delete=models.PROTECT,
        related_name="ledger_entries",
    )

    event = models.CharField(
        max_length=50,
        choices=LedgerEvent.choices,
    )

    reference_id = models.CharField(
        max_length=255,
        unique=True,
    )

    metadata = models.JSONField(
        default=dict,
        blank=True,
    )

    class Meta:
        db_table = "ledger_entries"

    def __str__(self):
        return f"{self.event} - {self.reference_id}"