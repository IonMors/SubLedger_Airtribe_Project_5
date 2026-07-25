from billing.views.payment import PaymentListAPIView
from billing.views.payment import PaymentDetailAPIView
from billing.views.invoice import InvoiceDetailAPIView
from billing.views.invoice import InvoiceAPIView
from django.urls import path
from billing.views.subscription import SubscriptionAPIView, SubscriptionDetailAPIView, SubscriptionCancelAPIView
from billing.views.plan import PlanAPIView, PlanDetailAPIView
from billing.views.invoice import InvoiceGenerateAPIView
from billing.views.payment import PaymentAPIView

urlpatterns = [

    path(
        "plans/",
        PlanAPIView.as_view(),
        name="plan-list-create",
    ),

    path(
        "plans/<int:plan_id>/",
        PlanDetailAPIView.as_view(),
        name="plan-detail",
    ),


    path(
        "subscriptions/",
        SubscriptionAPIView.as_view(),
        name="subscription",
    ),

    path(
    "subscriptions/<int:subscription_id>/",
    SubscriptionDetailAPIView.as_view(),
    ),

    path(
        "subscriptions/<int:subscription_id>/cancel/",
        SubscriptionCancelAPIView.as_view(),
    ),

    path(
        "invoices/",
        InvoiceAPIView.as_view(),
    ),

    path(
        "invoices/generate/",
        InvoiceGenerateAPIView.as_view(),
        name="invoice-generate",
    ),

    path(
    "invoices/<int:invoice_id>/",
    InvoiceDetailAPIView.as_view(),
    ),

    path(
    "payments/",
    PaymentAPIView.as_view(),
    name="payment-create",
),

    path(
    "payments/",
    PaymentListAPIView.as_view(),
),

path(
    "payments/<int:payment_id>/",
    PaymentDetailAPIView.as_view(),
),

]