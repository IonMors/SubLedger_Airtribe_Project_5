from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from customers.serializers.customer import CustomerSerializer
from customers.services.customer import CustomerService


class CustomerAPIView(APIView):

    def get(self, request):

        customers = CustomerService.list_customers()

        serializer = CustomerSerializer(
            customers,
            many=True,
        )

        return Response(serializer.data)

    def post(self, request):

        serializer = CustomerSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        customer = CustomerService.create_customer(
            serializer.validated_data
        )

        response_serializer = CustomerSerializer(
            customer
        )

        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED,
        )

class CustomerDetailAPIView(APIView):

    def get(self, request, customer_id):

        customer = CustomerService.get_customer(
            customer_id
        )

        return Response(
            CustomerSerializer(customer).data
        )


    def put(self, request, customer_id):

        serializer = CustomerSerializer(
            data=request.data,
            partial=True,
        )

        serializer.is_valid(
            raise_exception=True
        )

        customer = CustomerService.update_customer(
            customer_id,
            serializer.validated_data,
        )

        return Response(
            CustomerSerializer(customer).data
        )


    def delete(self, request, customer_id):

        CustomerService.deactivate_customer(
            customer_id
        )

        return Response(
            {
                "message":
                "Customer deactivated successfully."
            }
        )