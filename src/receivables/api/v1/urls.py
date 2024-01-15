from django.urls import path

from receivables.api.v1.views import (
    PortfolioReceivablesListAPIView,
    PortfolioReceivablesRetrieveAPIView,
    PortfolioReceivablesCheckoutAndWithdrawAPIView,
    PortfolioReceivablesCheckoutAndDepositAPIView,
)

app_name = 'v1.receivables'

urlpatterns = [
    path(
        '',
        PortfolioReceivablesListAPIView.as_view(),
        name='receivables-list',
    ),
    path(
        '<pk>/',
        PortfolioReceivablesRetrieveAPIView.as_view(),
        name='receivables-detail',
    ),
    path(
        '<pk>/checkout-and-deposit/',
        PortfolioReceivablesCheckoutAndDepositAPIView.as_view(),
        name='receivables-checkout-and-deposit',
    ),
    path(
        '<pk>/checkout-and-withdraw/',
        PortfolioReceivablesCheckoutAndWithdrawAPIView.as_view(),
        name='receivables-checkout-and-withdraw',
    ),
]
