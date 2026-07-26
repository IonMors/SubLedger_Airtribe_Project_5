from customers.views.customer import CustomerDetailAPIView
from django.urls import path

from customers.views.customer import CustomerAPIView

urlpatterns = [
    path(
        "",
        CustomerAPIView.as_view(),
        name="customers",
    ),

    path(
        "<int:customer_id>/",
        CustomerDetailAPIView.as_view(),
        name="customer-detail",
),
]