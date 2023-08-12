from rest_framework.routers import SimpleRouter

from transactions.api.v1.views import TradeViewSet, CashViewSet

app_name = 'v1.transactions'

router = SimpleRouter()

router.register('trades', TradeViewSet, 'trades')
router.register('cashes', CashViewSet, 'cashes')

urlpatterns = router.urls
