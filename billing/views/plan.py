from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from billing.serializers.plan import PlanSerializer
from billing.services.plan import PlanService


class PlanAPIView(APIView):

    def get(self, request):

        plans = PlanService.list_plans()

        serializer = PlanSerializer(
            plans,
            many=True,
        )

        return Response(serializer.data)

    def post(self, request):

        serializer = PlanSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        plan = PlanService.create_plan(
            serializer.validated_data
        )

        return Response(
            PlanSerializer(plan).data,
            status=status.HTTP_201_CREATED,
        )


class PlanDetailAPIView(APIView):

    def get(self, request, plan_id):

        plan = PlanService.get_plan(plan_id)

        return Response(
            PlanSerializer(plan).data
        )

    def put(self, request, plan_id):

        serializer = PlanSerializer(
            data=request.data,
            partial=True,
        )

        serializer.is_valid(
            raise_exception=True
        )

        plan = PlanService.update_plan(
            plan_id,
            serializer.validated_data,
        )

        return Response(
            PlanSerializer(plan).data
        )

    def delete(self, request, plan_id):

        PlanService.deactivate_plan(plan_id)

        return Response(
            {
                "message": "Plan deactivated successfully."
            }
        )