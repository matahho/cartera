from core.routers import NoPutRouter

from actions.sales.api.v1.views import SaleViewSet

app_name = 'v1.sale'

router = NoPutRouter()

router.register('', SaleViewSet, 'sale')

urlpatterns = router.urls
