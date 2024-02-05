from django.urls import path

from actions.checkouts.api.v1.views import (
    CheckoutAndDepositDeleteAPIView,
    CheckoutAndWithdrawalDeleteAPIView,
)

urlpatterns = [
    path(
        'checkout-and-deposits/<uuid>/',
        CheckoutAndDepositDeleteAPIView.as_view(),
        name='checkout-and-deposits-detail',
    ),
    path(
        'checkout-and-withdrawals/<uuid>/',
        CheckoutAndWithdrawalDeleteAPIView.as_view(),
        name='checkout-and-withdrawals-detail',
    ),
]
