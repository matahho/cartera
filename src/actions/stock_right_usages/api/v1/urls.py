from core.routers import NoPutRouter

from actions.stock_right_usages.api.v1.views import StockRightUsageViewSet

app_name = 'v1.stock_right_usages'

router = NoPutRouter()

router.register('', StockRightUsageViewSet, 'stock-right-usages')

urlpatterns = router.urls
