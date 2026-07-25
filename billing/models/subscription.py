from django.db import models
from django.utils import timezone

from billing.models.plan import Plan
from common.models.base_model import BaseModel
from customers.models.customer import Customer


class SubscriptionStatus(models.TextChoices):
    ACTIVE = "ACTIVE", "Active"
    CANCELLED = "CANCELLED", "Cancelled"
    EXPIRED = "EXPIRED", "Expired"


# The related_name attribute defines the name of the reverse relationship from the target model back to the model where the ForeignKey is defined.

class Subscription(BaseModel):
    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name="subscriptions",
    )

    plan = models.ForeignKey(
        Plan,
        on_delete=models.PROTECT,
        related_name="subscriptions",
    )

    status = models.CharField(
        max_length=20,
        choices=SubscriptionStatus.choices,
        default=SubscriptionStatus.ACTIVE,
    )

    start_date = models.DateField(
        default=timezone.localdate,
    )

    end_date = models.DateField(
        null=True,
        blank=True,
    )

    class Meta:
        db_table = "subscriptions"

        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.customer.name} - {self.plan.name}"