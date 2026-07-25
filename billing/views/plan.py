from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from billing.serializers.plan import PlanSerializer
from billing.services.plan import PlanService


class PlanListCreateAPIView(APIView):

    def get(self, request):
        plans = PlanService.list_plans()
        serializer = PlanSerializer(plans, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = PlanSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        plan = PlanService.create_plan(
            serializer.validated_data
        )

        return Response(
            PlanSerializer(plan).data,
            status=status.HTTP_201_CREATED,
        )
