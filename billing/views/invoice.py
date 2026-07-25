from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from billing.serializers.invoice import (
    InvoiceGenerateSerializer,
    InvoiceSerializer,
)
from billing.services.invoice import InvoiceService


class InvoiceGenerateAPIView(APIView):

    def post(self, request):

        serializer = InvoiceGenerateSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        invoice = InvoiceService.generate_invoice(
            serializer.validated_data["subscription_id"]
        )

        return Response(
            InvoiceSerializer(invoice).data,
            status=status.HTTP_201_CREATED,
        )