from core.routers import NoPutRouter

from actions.capital_raise.api.v1.views import CapitalRaiseViewSet

app_name = 'v1.capital_raise'

router = NoPutRouter()

router.register('', CapitalRaiseViewSet, 'capital-raises')

urlpatterns = router.urls
