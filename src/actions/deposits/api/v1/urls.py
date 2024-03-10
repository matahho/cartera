from core.routers import NoPutRouter

from actions.deposits.api.v1.views import DepositViewSet

app_name = 'v1.deposit'

router = NoPutRouter()

router.register('', DepositViewSet, 'deposit')

urlpatterns = router.urls
