from billing.models.payment_attempt import PaymentAttempt


class PaymentRepository:

    @staticmethod
    def create(**kwargs):
        return PaymentAttempt.objects.create(**kwargs)

    @staticmethod
    def get_by_id(payment_id):

        return (
            PaymentAttempt.objects
            .filter(id=payment_id)
            .first()
        )

    @staticmethod
    def list():

        return (
            PaymentAttempt.objects
            .select_related("invoice")
            .order_by("-created_at")
        )