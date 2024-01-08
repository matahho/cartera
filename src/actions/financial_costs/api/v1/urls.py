from rest_framework.routers import SimpleRouter

from actions.financial_costs.api.v1.views import FinancialCostViewSet

app_name = 'v1.financial_costs'

router = SimpleRouter()

router.register('', FinancialCostViewSet, 'financial-costs')

urlpatterns = router.urls
