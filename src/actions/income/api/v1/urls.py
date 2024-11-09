from core.routers import NoPutRouter

from actions.income.api.v1.views import IncomeViewSet


app_name = 'v1.incomes'

router = NoPutRouter()

router.register('', IncomeViewSet, 'incomes')

urlpatterns = router.urls
