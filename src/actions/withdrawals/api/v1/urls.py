from rest_framework.routers import SimpleRouter

from actions.withdrawals.api.v1.views import WithdrawalViewSet

app_name = 'v1.withdrawal'

router = SimpleRouter()

router.register('', WithdrawalViewSet, 'withdrawal')

urlpatterns = router.urls
