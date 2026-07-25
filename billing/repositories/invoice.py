from billing.models.invoice import Invoice


class InvoiceRepository:

    @staticmethod
    def create(**kwargs):
        return Invoice.objects.create(**kwargs)

    @staticmethod
    def get_by_id(invoice_id):
        return Invoice.objects.filter(
            id=invoice_id
        ).first()

    @staticmethod
    def save(invoice):
        invoice.save()
        return invoice

    @staticmethod
    def list():
        return Invoice.objects.select_related(
            "subscription",
            "customer",
        ) .order_by("-created_at")