from django.urls import path
from rest_framework.routers import SimpleRouter

from actions.checkouts.api.v1.views import (
    CheckoutAndDepositDeleteAPIView,
    CheckoutAndWithdrawalViewSet,
)

router = SimpleRouter()
router.register(
    'checkout-and-withdrawals/',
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
