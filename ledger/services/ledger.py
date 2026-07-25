import uuid

from ledger.repositories.ledger import LedgerRepository
from ledger.models.ledger_entry import LedgerEvent


class LedgerService:

    @staticmethod
    def invoice_created(customer, invoice):

        return LedgerRepository.create(
            customer=customer,
            invoice=invoice,
            event=LedgerEvent.INVOICE_CREATED,
            reference_id=str(uuid.uuid4()),
            metadata={
                "invoice_id": invoice.id,
            },
        )
    
    @staticmethod
    def payment_success(customer, invoice, payment_attempt):
        return LedgerRepository.create(
            customer=customer,
            invoice=invoice,
            event=LedgerEvent.PAYMENT_SUCCESS,
            reference_id=str(uuid.uuid4()),
            metadata={
                "payment_attempt_id": payment_attempt.id,
            },
        )

    @staticmethod
    def payment_failure(customer, invoice, payment_attempt):
        return LedgerRepository.create(
            customer=customer,
            invoice=invoice,
            event=LedgerEvent.PAYMENT_FAILURE,
            reference_id=str(uuid.uuid4()),
            metadata={
                "payment_attempt_id": payment_attempt.id,
            },
        )

    @staticmethod
    def list_entries():

        return LedgerRepository.list()


    @staticmethod
    def customer_entries(customer_id):

        return LedgerRepository.list_by_customer(customer_id)