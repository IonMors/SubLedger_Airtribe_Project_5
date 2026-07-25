from rest_framework.response import Response
from rest_framework.views import APIView

from ledger.serializers.ledger import LedgerSerializer
from ledger.services.ledger import LedgerService


class LedgerAPIView(APIView):

    def get(self, request):
        entries = LedgerService.list_entries()
        return Response(
            LedgerSerializer(
                entries,
                many=True,
            ).data
        )

class CustomerLedgerAPIView(APIView):
    def get(self, request, customer_id):
        entries = LedgerService.customer_entries(
            customer_id
        )
        return Response(
            LedgerSerializer(
                entries,
                many=True,
            ).data
        )