from django.urls import path
from core.routers import NoPutRouter

from actions.checkouts.api.v1.views import (
    CheckoutAndDepositDeleteAPIView,
    CheckoutAndWithdrawalViewSet,
)

router = NoPutRouter()
router.register(
    'checkout-and-withdrawals',
    CheckoutAndWithdrawalViewSet,
    'checkout-and-withdrawals',
)

urlpatterns = [
    path(
        'checkout-and-deposits/<uuid>/',
        CheckoutAndDepositDeleteAPIView.as_view(),
        name='checkout-and-deposits-detail',
    ),
] + router.urls
