from decimal import Decimal

from django.db import transaction

from billing.models.invoice import InvoiceStatus
from billing.models.payment_attempt import PaymentStatus
from billing.repositories.invoice import InvoiceRepository
from billing.repositories.payment import PaymentRepository
from ledger.services.ledger import LedgerService


class PaymentService:

    @staticmethod
    @transaction.atomic
    def record_payment(data):

        invoice = InvoiceRepository.get_by_id(
            data["invoice_id"]
        )

        if not invoice:
            raise ValueError("Invoice not found.")

        remaining = invoice.amount_due - invoice.amount_paid

        if (
            data["status"] == PaymentStatus.SUCCESS
            and data["amount"] > remaining
        ):
            raise ValueError(
                "Payment exceeds remaining balance."
            )

        payment = PaymentRepository.create(
            invoice=invoice,
            amount=data["amount"],
            currency=invoice.currency,
            status=data["status"],
            provider_reference=data["provider_reference"],
            failure_reason=data.get(
                "failure_reason",
                "",
            ),
        )

        if payment.status == PaymentStatus.FAILED:

            LedgerService.payment_failure(
                invoice.subscription.customer,
                invoice,
                payment,
            )

            return payment

        invoice.amount_paid += payment.amount

        if invoice.amount_paid == invoice.amount_due:

            invoice.status = InvoiceStatus.PAID

        else:

            invoice.status = (
                InvoiceStatus.PARTIALLY_PAID
            )

        InvoiceRepository.save(invoice)

        LedgerService.payment_success(
            invoice.subscription.customer,
            invoice,
            payment,
        )

        return payment

    @staticmethod
    def list_payments():
        return PaymentRepository.list()


    @staticmethod
    def get_payment(payment_id):

        payment = PaymentRepository.get_by_id(payment_id)

        if not payment:
            raise ValueError("Payment not found.")
        
        return payment