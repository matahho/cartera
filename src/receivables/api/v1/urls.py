from django.urls import path, include

from core.routers import NoPutRouter
from receivables.api.v1.views import (
    PortfolioReceivablesCheckoutAndWithdrawAPIView,
    PortfolioReceivablesCheckoutAndDepositAPIView,
    PortfolioReceivablesViewSet,
)

app_name = 'v1.receivables'

router = NoPutRouter()
router.register(r'', PortfolioReceivablesViewSet, basename='receivables')


urlpatterns = [
    path('', include(router.urls)),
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
