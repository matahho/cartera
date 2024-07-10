from actions.option_settlements.api.v1.views import (
    LongSettlementAPIView,
    ShortSettlementAPIView,
)
from core.routers import NoPutRouter

app_name = 'v1.option_settlement'

router = NoPutRouter()

router.register('long', LongSettlementAPIView, 'long-settlements')
router.register('short', ShortSettlementAPIView, 'short-settlements')

urlpatterns = router.urls
