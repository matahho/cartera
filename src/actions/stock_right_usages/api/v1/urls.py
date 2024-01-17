from rest_framework.routers import SimpleRouter

from actions.stock_right_usages.api.v1.views import StockRightUsageViewSet

app_name = 'v1.stock_right_usages'

router = SimpleRouter()

router.register('', StockRightUsageViewSet, 'stock-right-usages')

urlpatterns = router.urls
