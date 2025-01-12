from core.routers import NoPutRouter

from actions.denied_stock_right_usages.api.v1.views import DeniedStockRightUsageViewSet

app_name = 'v1.denied_stock_right_usages'

router = NoPutRouter()

router.register('', DeniedStockRightUsageViewSet, 'denied-stock-right-usages')

urlpatterns = router.urls
