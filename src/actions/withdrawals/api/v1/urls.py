from core.routers import NoPutRouter

from actions.withdrawals.api.v1.views import WithdrawalViewSet

app_name = 'v1.withdrawal'

router = NoPutRouter()

router.register('', WithdrawalViewSet, 'withdrawal')

urlpatterns = router.urls
