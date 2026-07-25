from rest_framework import serializers

from ledger.models.ledger_entry import LedgerEntry


class LedgerSerializer(serializers.ModelSerializer):

    class Meta:

        model = LedgerEntry

        fields = "__all__"