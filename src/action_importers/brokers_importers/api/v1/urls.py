from action_importers.brokers_importers.api.v1.views import (
    BrokerTradeImportRequestsViewSet,
)
from core.routers import NoPutRouter

app_name = 'v1.brokers_importers'

router = NoPutRouter()

router.register('', BrokerTradeImportRequestsViewSet, 'broker-trade-import-requests')

urlpatterns = router.urls
