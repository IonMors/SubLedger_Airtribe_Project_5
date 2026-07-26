from decimal import Decimal

from django.test import TestCase

from customers.models.customer import Customer
from billing.models.plan import Plan
from billing.models.invoice import InvoiceStatus
from billing.services.invoice import InvoiceService
from billing.services.payment import PaymentService
from billing.services.subscription import SubscriptionService


def make_customer(email="carol@test.com"):
    return Customer.objects.create(name="Carol", email=email)


def make_plan(price="100.00"):
    return Plan.objects.create(
        name="Standard",
        price=price,
        currency="USD",
        billing_cycle="MONTHLY",
        is_active=True,
    )


def make_invoice(customer, plan):
    subscription = SubscriptionService.create_subscription({
        "customer_id": customer.id,
        "plan_id": plan.id,
    })
    return InvoiceService.generate_invoice(subscription.id)


class PaymentServiceTest(TestCase):

    def test_reject_overpayment(self):
        """Test 6 — Reject Overpayment (amount > amount_due)."""

        customer = make_customer(email="carol1@test.com")
        plan = make_plan()
        invoice = make_invoice(customer, plan)

        with self.assertRaises(ValueError) as ctx:
            PaymentService.record_payment({
                "invoice_id": invoice.id,
                "amount": Decimal("200.00"),   # More than amount_due of 100.00
                "status": "SUCCESS",
                "provider_reference": "PAY-OVER-001",
            })

        self.assertIn("exceeds", str(ctx.exception).lower())

    def test_failed_payment_does_not_update_invoice(self):
        """Test 7 — Failed Payment Does Not Update Invoice amount_paid or status."""

        customer = make_customer(email="carol2@test.com")
        plan = make_plan()
        invoice = make_invoice(customer, plan)

        original_amount_paid = invoice.amount_paid
        original_status = invoice.status

        PaymentService.record_payment({
            "invoice_id": invoice.id,
            "amount": Decimal("100.00"),
            "status": "FAILED",
            "provider_reference": "PAY-FAIL-001",
            "failure_reason": "Insufficient funds",
        })

        invoice.refresh_from_db()

        self.assertEqual(invoice.amount_paid, original_amount_paid)
        self.assertEqual(invoice.status, original_status)

    def test_full_payment_changes_status_to_paid(self):
        """Test 8 — Full Payment Changes Invoice Status to PAID."""

        customer = make_customer(email="carol3@test.com")
        plan = make_plan()
        invoice = make_invoice(customer, plan)

        PaymentService.record_payment({
            "invoice_id": invoice.id,
            "amount": Decimal("100.00"),   # Exact amount_due
            "status": "SUCCESS",
            "provider_reference": "PAY-FULL-001",
        })

        invoice.refresh_from_db()

        self.assertEqual(invoice.amount_paid, Decimal("100.00"))
        self.assertEqual(invoice.status, InvoiceStatus.PAID)
