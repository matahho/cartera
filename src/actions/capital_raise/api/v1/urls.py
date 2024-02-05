from rest_framework.routers import SimpleRouter

from actions.capital_raise.api.v1.views import CapitalRaiseViewSet

app_name = 'v1.capital_raise'

router = SimpleRouter()

router.register('', CapitalRaiseViewSet, 'capital-raises')

urlpatterns = router.urls
