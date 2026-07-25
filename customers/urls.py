from django.urls import path

from customers.views.customer import CustomerAPIView

urlpatterns = [
    path(
        "",
        CustomerAPIView.as_view(),
        name="customers",
    ),
]