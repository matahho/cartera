from commissions.cashbacks.api.v1.views.cashback import CashbackViewSet
from core.routers import NoPutRouter

cashback_router = NoPutRouter()
cashback_router.register('', CashbackViewSet, basename='cashback')


urlpatterns = cashback_router.urls
