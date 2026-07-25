from django.urls import path
from billing.views.subscription import SubscriptionAPIView
from billing.views.plan import PlanListCreateAPIView
from billing.views.invoice import InvoiceGenerateAPIView
from billing.views.payment import PaymentAPIView

urlpatterns = [

    path(
        "plans/",
        PlanListCreateAPIView.as_view(),
        name="plan-list-create",
    ),

    path(
        "subscriptions/",
        SubscriptionAPIView.as_view(),
        name="subscription-create",
    ),

    path(
        "invoices/generate/",
        InvoiceGenerateAPIView.as_view(),
        name="invoice-generate",
    ),

    path(
    "payments/",
    PaymentAPIView.as_view(),
    name="payment-create",
),

]