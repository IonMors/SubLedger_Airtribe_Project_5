from rest_framework import serializers

from billing.models.subscription import Subscription


class SubscriptionSerializer(serializers.ModelSerializer):

    customer_id = serializers.IntegerField(write_only=True)

    plan_id = serializers.IntegerField(write_only=True)

    start_date = serializers.DateField(required=False)

    status = serializers.CharField(required=False)

    class Meta:
        model = Subscription

        fields = (
            "id",
            "customer_id",
            "plan_id",
            "status",
            "start_date",
            "end_date",
            "created_at",
            "updated_at",
        )

        read_only_fields = (
            "id",
            "created_at",
            "updated_at",
        )