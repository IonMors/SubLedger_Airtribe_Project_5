from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from billing.serializers.subscription import SubscriptionSerializer
from billing.services.subscription import SubscriptionService


class SubscriptionAPIView(APIView):

    def post(self, request):

        serializer = SubscriptionSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        try:
            subscription = SubscriptionService.create_subscription(
                serializer.validated_data
            )
        except ValueError as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            SubscriptionSerializer(subscription).data,
            status=status.HTTP_201_CREATED,
        )