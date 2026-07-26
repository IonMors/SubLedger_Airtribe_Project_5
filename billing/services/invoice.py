from customers.models import customer
from datetime import timedelta

from django.utils import timezone

from billing.models.invoice import InvoiceStatus
from billing.repositories.invoice import InvoiceRepository
from billing.repositories.subscription import SubscriptionRepository
from ledger.services.ledger import LedgerService
from billing.models.subscription import SubscriptionStatus

class InvoiceService:

    @staticmethod
    def generate_invoice(subscription_id):

        subscription = SubscriptionRepository.get_by_id(
            subscription_id
        )

        if not subscription:
            raise ValueError("Subscription not found.")

        if subscription.status != SubscriptionStatus.ACTIVE:
            raise ValueError(
                "Subscription is not active."
            )

        today = timezone.now().date()

        invoice = InvoiceRepository.create(
            customer = subscription.customer,
            subscription=subscription,
            amount_due=subscription.plan.price,
            amount_paid=0,
            currency=subscription.plan.currency,
            status=InvoiceStatus.ISSUED,
            period_start=today,
            period_end=today + timedelta(days=30),
            due_date=today + timedelta(days=7),
        )

        LedgerService.invoice_created(
            subscription.customer,
            invoice,
        )

        return invoice
    
    @staticmethod
    def list_invoices():

        return InvoiceRepository.list()

    @staticmethod
    def get_invoice(invoice_id):

        invoice = InvoiceRepository.get_by_id(
            invoice_id
        )

        if not invoice:
            raise ValueError(
                "Invoice not found."
            )

        return invoice