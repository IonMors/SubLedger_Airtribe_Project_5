from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from billing.serializers.payment import PaymentSerializer
from billing.services.payment import PaymentService


class PaymentAPIView(APIView):

    def post(self, request):

        serializer = PaymentSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        payment = PaymentService.record_payment(
            serializer.validated_data
        )

        return Response(
            PaymentSerializer(payment).data,
            status=status.HTTP_201_CREATED,
        )

class PaymentListAPIView(APIView):

    def get(self, request):

        payments = PaymentService.list_payments()

        return Response(
            PaymentSerializer(
                payments,
                many=True,
            ).data
        )

class PaymentDetailAPIView(APIView):

    def get(self, request, payment_id):

        payment = PaymentService.get_payment(
            payment_id
        )

        return Response(
            PaymentSerializer(payment).data
        )