from core.routers import NoPutRouter

from actions.security_deposits.api.v1.views import SecurityDepositViewSet

app_name = 'v1.security_deposits'

router = NoPutRouter()

router.register('', SecurityDepositViewSet, 'security-deposits')

urlpatterns = router.urls
