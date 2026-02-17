from brokers.api.v1.views.broker import BrokerViewSet
from core.routers import NoPutRouter

app_name = 'v1.brokers'

router = NoPutRouter()

router.register('', BrokerViewSet, 'brokers')

urlpatterns = router.urls
