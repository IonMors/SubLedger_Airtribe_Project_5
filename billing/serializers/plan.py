from rest_framework import serializers
from billing.models.plan import Plan


class PlanSerializer(serializers.ModelSerializer):

    class Meta:
        model = Plan
        fields = (
            "id",
            "name",
            "description",
            "price",
            "currency",
            "billing_cycle",
            "is_active",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "created_at",
            "updated_at",
        )
