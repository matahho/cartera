from commissions.api.v1.views.views import TradeCommissionViewSet
from core.routers import NoPutRouter

app_name = 'v1.commissions'

router = NoPutRouter()

router.register('', TradeCommissionViewSet, 'commission')

urlpatterns = router.urls
