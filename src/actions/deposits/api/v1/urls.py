from rest_framework.routers import SimpleRouter

from actions.deposits.api.v1.views import DepositViewSet

app_name = 'v1.deposit'

router = SimpleRouter()

router.register('', DepositViewSet, 'deposit')

urlpatterns = router.urls
