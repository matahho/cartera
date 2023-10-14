from rest_framework.routers import SimpleRouter

from actions.sales.api.v1.views import SaleViewSet

app_name = 'v1.sale'

router = SimpleRouter()

router.register('', SaleViewSet, 'sale')

urlpatterns = router.urls
