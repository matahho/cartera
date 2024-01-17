from rest_framework.routers import SimpleRouter

from actions.stock_right_dismissals.api.v1.views import StockRightDismissalViewSet

app_name = 'v1.stock_right_dismissals'

router = SimpleRouter()

router.register('', StockRightDismissalViewSet, 'stock-right-dismissals')

urlpatterns = router.urls
