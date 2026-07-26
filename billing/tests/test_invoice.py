from decimal import Decimal
from django.test import TestCase

from customers.models.customer import Customer
from billing.models.plan import Plan
from billing.models.invoice import InvoiceStatus
from billing.models.subscription import SubscriptionStatus
from billing.services.invoice import InvoiceService
from billing.services.subscription import SubscriptionService


def make_customer(email="bob@test.com"):
    return Customer.objects.create(name="Bob", email=email)


def make_plan(price=Decimal("100.00")):
    return Plan.objects.create(
        name="Basic",
        price=price,
        currency="USD",
        billing_cycle="MONTHLY",
        is_active=True,
    )


def make_active_subscription(customer, plan):
    return SubscriptionService.create_subscription({
        "customer_id": customer.id,
        "plan_id": plan.id,
    })


class InvoiceServiceTest(TestCase):

    def test_invoice_generation(self):
        """Test 5 — Invoice Generation creates invoice with correct fields."""

        customer = make_customer()
        plan = make_plan()
        subscription = make_active_subscription(customer, plan)

        invoice = InvoiceService.generate_invoice(subscription.id)

        self.assertIsNotNone(invoice)
        self.assertEqual(invoice.subscription, subscription)
        self.assertEqual(invoice.amount_due, plan.price)
        self.assertEqual(invoice.amount_paid, 0)
        self.assertEqual(invoice.currency, plan.currency)
        self.assertEqual(invoice.status, InvoiceStatus.ISSUED)
