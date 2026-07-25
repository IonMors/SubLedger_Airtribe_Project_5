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