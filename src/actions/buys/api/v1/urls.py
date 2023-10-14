from rest_framework.routers import SimpleRouter

from actions.buys.api.v1.views import BuyViewSet

app_name = 'v1.buy'

router = SimpleRouter()

router.register('', BuyViewSet, 'buy')

urlpatterns = router.urls
