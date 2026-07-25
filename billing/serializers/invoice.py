from rest_framework import serializers

from billing.models.invoice import Invoice


class InvoiceGenerateSerializer(serializers.Serializer):
    subscription_id = serializers.IntegerField()


class InvoiceSerializer(serializers.ModelSerializer):

    class Meta:
        model = Invoice

        fields = (
            "id",
            "subscription",
            "amount_due",
            "amount_paid",
            "currency",
            "status",
            "period_start",
            "period_end",
            "due_date",
            "created_at",
            "updated_at",
        )