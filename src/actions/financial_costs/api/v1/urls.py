from core.routers import NoPutRouter

from actions.financial_costs.api.v1.views import FinancialCostViewSet

app_name = 'v1.financial_costs'

router = NoPutRouter()

router.register('', FinancialCostViewSet, 'financial-costs')

urlpatterns = router.urls
