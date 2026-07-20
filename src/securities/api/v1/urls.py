from django.urls import path

from core.routers import NoPutRouter
from securities.api.v1.views.kardex import KardexViewSet
from securities.api.v1.views.security_per_broker import (
    PortfolioBrokersAssetsListAPIView,
)
from securities.api.v1.views.options import PortfolioOptionsViewSet
from securities.api.v1.views.owned_securities import (
    OwnedSecuritiesListAPIView,
)
from securities.api.v1.views.ptd_trades import PTDTradesViewSet
from securities.api.v1.views.security_filter import SecurityFilterViewSet
from securities.api.v1.views.security_performance import SecurityViewSet
from securities.api.v1.views.value_trend import SecurityValueTrendViewSet
from securities.api.v1.views.volume_trend import SecurityVolumeTrendViewSet

app_name = 'v1.security_performance'

router = NoPutRouter()

router.register('filters', SecurityFilterViewSet, basename='filters')
router.register('', SecurityViewSet, 'security')
router.register('options', PortfolioOptionsViewSet, basename='options')
router.register('kardex', KardexViewSet, basename='kardex')
router.register('ptd-trades', PTDTradesViewSet, basename='ptd-trades')
router.register(
    '(?P<security_id>[^/.]+)/value-trend',
    SecurityValueTrendViewSet,
    basename='value-trend',
)
router.register(
    '(?P<security_id>[^/.]+)/volume-trend',
    SecurityVolumeTrendViewSet,
    basename='volume-trend',
)
urlpatterns = [
    path(
        'owned-securities/',
        OwnedSecuritiesListAPIView.as_view(),
        name='owned-securities',
    ),
    path(
        'brokers-assets/',
        PortfolioBrokersAssetsListAPIView.as_view(),
        name='brokers-assets',
    ),
] + router.urls
