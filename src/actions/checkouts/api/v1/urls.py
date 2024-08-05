from actions.checkouts.api.v1.views import (
    CheckoutAndWithdrawalViewSet,
    CheckoutAndDepositViewSet,
)
from core.routers import NoPutRouter

router = NoPutRouter()
router.register(
    'checkout-and-withdrawals',
    CheckoutAndWithdrawalViewSet,
    'checkout-and-withdrawals',
)
router.register(
    'checkout-and-deposits',
    CheckoutAndDepositViewSet,
    'checkout-and-deposits',
)
urlpatterns = router.urls
