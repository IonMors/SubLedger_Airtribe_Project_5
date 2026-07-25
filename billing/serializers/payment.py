from rest_framework import serializers

from billing.models.payment_attempt import PaymentAttempt


class PaymentSerializer(serializers.ModelSerializer):

    invoice_id = serializers.IntegerField(write_only=True)

    class Meta:

        model = PaymentAttempt

        fields = (
            "id",
            "invoice_id",
            "amount",
            "currency",
            "status",
            "provider_reference",
            "failure_reason",
            "created_at",
        )

        read_only_fields = (
            "id",
            "created_at",
        )