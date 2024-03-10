from actions.buys.api.v1.views import BuyViewSet
from core.routers import NoPutRouter

app_name = 'v1.buy'

router = NoPutRouter()

router.register('', BuyViewSet, 'buy')

urlpatterns = router.urls
