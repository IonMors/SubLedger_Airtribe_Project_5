from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from billing.serializers.subscription import SubscriptionSerializer
from billing.services.subscription import SubscriptionService
from billing.serializers.subscription import (
    SubscriptionSerializer,
)
from billing.services.subscription import (
    SubscriptionService,
)

class SubscriptionAPIView(APIView):

    def get(self, request):

        subscriptions = SubscriptionService.list_subscriptions()

        serializer = SubscriptionSerializer(
            subscriptions,
            many=True,
        )

        return Response(serializer.data)
        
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

class SubscriptionDetailAPIView(APIView):

    def get(self, request, subscription_id):

        subscription = (
            SubscriptionService.get_subscription(
                subscription_id
            )
        )

        return Response(
            SubscriptionSerializer(
                subscription
            ).data
        )

class SubscriptionCancelAPIView(APIView):

    def put(self, request, subscription_id):

        subscription = (
            SubscriptionService.cancel_subscription(
                subscription_id
            )
        )

        return Response(
            SubscriptionSerializer(
                subscription
            ).data
        )