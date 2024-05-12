from core.routers import NoPutRouter

from actions.capital_raise.api.v1.views import (
    CapitalRaiseViewSet,
    CapitalRaiseRegistrationViewSet,
)

app_name = 'v1.capital_raise'

router = NoPutRouter()

router.register(
    'registrations', CapitalRaiseRegistrationViewSet, 'capital-raise-registrations'
)
router.register('', CapitalRaiseViewSet, 'capital-raises')

urlpatterns = router.urls
