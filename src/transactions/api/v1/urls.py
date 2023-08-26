from rest_framework.routers import SimpleRouter

from transactions.api.v1.views import (
    TradeViewSet,
    CashViewSet,
    InterestWageViewSet
)

app_name = 'v1.transactions'

router = SimpleRouter()

router.register('trades', TradeViewSet, 'trades')
router.register('cashes', CashViewSet, 'cashes')
router.register('interest_wage', InterestWageViewSet, 'interest_wage')

urlpatterns = router.urls
