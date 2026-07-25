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

class InvoiceAPIView(APIView):

    def get(self, request):

        invoices = InvoiceService.list_invoices()

        serializer = InvoiceSerializer(
            invoices,
            many=True,
        )

        return Response(serializer.data)

class InvoiceDetailAPIView(APIView):

    def get(self, request, invoice_id):

        invoice = InvoiceService.get_invoice(
            invoice_id
        )

        return Response(
            InvoiceSerializer(invoice).data
        )