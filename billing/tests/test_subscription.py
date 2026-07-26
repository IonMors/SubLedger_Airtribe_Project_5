from django.test import TestCase

from customers.models.customer import Customer
from billing.models.plan import Plan
from billing.models.subscription import SubscriptionStatus
from billing.services.subscription import SubscriptionService


def make_customer(email="alice@test.com"):
    return Customer.objects.create(name="Alice", email=email)


def make_plan(is_active=True, price="99.00"):
    return Plan.objects.create(
        name="Pro",
        price=price,
        currency="USD",
        billing_cycle="MONTHLY",
        is_active=is_active,
    )


class SubscriptionServiceTest(TestCase):

    def test_cannot_subscribe_to_inactive_plan(self):
        """Test 3 — Cannot Subscribe to Inactive Plan."""

        customer = make_customer()
        inactive_plan = make_plan(is_active=False)

        with self.assertRaises(ValueError) as ctx:
            SubscriptionService.create_subscription({
                "customer_id": customer.id,
                "plan_id": inactive_plan.id,
            })

        self.assertIn("inactive", str(ctx.exception).lower())

    def test_no_duplicate_active_subscription(self):
        """Test 4 — No Duplicate Active Subscription."""

        customer = make_customer()
        plan = make_plan()

        # First subscription — should succeed
        SubscriptionService.create_subscription({
            "customer_id": customer.id,
            "plan_id": plan.id,
        })

        # Second subscription for same customer+plan — should fail
        with self.assertRaises(ValueError) as ctx:
            SubscriptionService.create_subscription({
                "customer_id": customer.id,
                "plan_id": plan.id,
            })

        self.assertIn("already has an active subscription", str(ctx.exception).lower())
