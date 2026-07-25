from ledger.models.ledger_entry import LedgerEntry


class LedgerRepository:

    @staticmethod
    def create(**kwargs):
        return LedgerEntry.objects.create(**kwargs)

    @staticmethod
    def get_by_reference(reference_id):
        return LedgerEntry.objects.filter(
            reference_id=reference_id
        ).first()

    @staticmethod
    def list_by_customer(customer):
        return LedgerEntry.objects.filter(
            customer=customer
        ).order_by("-created_at")