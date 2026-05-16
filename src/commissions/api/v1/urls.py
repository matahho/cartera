from django.urls import include, path
from commissions.api.v1.views.trade_commission import TradeCommissionViewSet
from core.routers import NoPutRouter

app_name = 'v1.commissions'

commissions_router = NoPutRouter()

commissions_router.register('', TradeCommissionViewSet, 'commission')

urlpatterns = [
    path('', include(commissions_router.urls)),
]
