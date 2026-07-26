from django.urls import path

from ledger.views.ledger import CustomerLedgerAPIView, LedgerAPIView

urlpatterns = [
    path("", LedgerAPIView.as_view(), name="ledger-list"),
    path("customer/<int:customer_id>/", CustomerLedgerAPIView.as_view(), name="customer-ledger"),
]