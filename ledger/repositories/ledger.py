from ledger.models.ledger_entry import LedgerEntry


class LedgerRepository:

    @staticmethod
    def create(**kwargs):
        return LedgerEntry.objects.create(**kwargs)

    @staticmethod
    def list():

        return (
            LedgerEntry.objects
            .select_related(
                "customer",
                "invoice",
            )
            .all()
            .order_by("-created_at")
        )

    @staticmethod
    def get_by_reference(reference_id):
        return LedgerEntry.objects.filter(
            reference_id=reference_id
        ).first()

    @staticmethod
    def list_by_customer(customer_id):
        return (
            LedgerEntry.objects
            .select_related(
                "customer",
                "invoice",
            )
            .filter(customer_id=customer_id)
            .order_by("-created_at")
        )