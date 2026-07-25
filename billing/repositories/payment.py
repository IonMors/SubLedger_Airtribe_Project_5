from billing.models.payment_attempt import PaymentAttempt


class PaymentRepository:

    @staticmethod
    def create(**kwargs):
        return PaymentAttempt.objects.create(**kwargs)