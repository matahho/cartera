from actions.stock_right_dismissals.api.v1.views import StockRightDismissalViewSet
from core.routers import NoPutRouter

app_name = 'v1.stock_right_dismissals'

router = NoPutRouter()

router.register('', StockRightDismissalViewSet, 'stock-right-dismissals')

urlpatterns = router.urls
