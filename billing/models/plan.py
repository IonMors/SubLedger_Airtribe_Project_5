from django.db import models
from common.models.base_model import BaseModel
from django.core.validators import MinValueValidator
from decimal import Decimal

class Currency(models.TextChoices):
    INR = "INR", "Indian Rupee"
    USD = "USD", "US Dollar"

class BillingCycle(models.TextChoices):
    MONTHLY = "MONTHLY", "Monthly"
    QUARTERLY = "QUARTERLY", "Quarterly"
    YEARLY = "YEARLY", "Yearly"

class Plan(BaseModel):
    """
    Subscription plan offered to customer.
    """

    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))] # Price must be greater than 0
    )
    currency = models.CharField(
        max_length=3,
        choices=Currency.choices,
        default=Currency.INR,
    )
    billing_cycle = models.CharField(
        max_length=20,
        choices=BillingCycle.choices,
        default=BillingCycle.MONTHLY,
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "plans"
        ordering = ["price", "name"]

    def __str__(self):
        return f"{self.name} (s{self.currency} {self.price})"