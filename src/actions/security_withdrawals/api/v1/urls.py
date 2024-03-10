from core.routers import NoPutRouter

from actions.security_withdrawals.api.v1.views import SecurityWithdrawalViewSet

app_name = 'v1.security_withdrawals'

router = NoPutRouter()

router.register('', SecurityWithdrawalViewSet, 'security-withdrawals')

urlpatterns = router.urls
