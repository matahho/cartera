from actions.cost_amendments.api.v1.views.cost_amendment import (
    CostAmendmentViewSet,
)
from core.routers import NoPutRouter

app_name = 'v1.cost_amendments'

router = NoPutRouter()

router.register('', CostAmendmentViewSet, 'cost-amendments')

urlpatterns = router.urls
