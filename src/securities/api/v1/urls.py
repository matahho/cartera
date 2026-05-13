from django.urls import path

from core.routers import NoPutRouter
from securities.api.v1.views.kardex import KardexViewSet
from securities.api.v1.views.options import PortfolioOptionsViewSet
from securities.api.v1.views.owned_securities import OwnedSecuritiesListAPIView
from securities.api.v1.views.ptd_trades import PTDTradesAPIView
from securities.api.v1.views.security_performance import SecurityViewSet
from securities.api.v1.views.value_trend import SecurityValueTrendViewSet
from securities.api.v1.views.volume_trend import SecurityVolumeTrendViewSet

app_name = 'v1.security_performance'

router = NoPutRouter()

router.register('', SecurityViewSet, 'security')
router.register('options', PortfolioOptionsViewSet, basename='options')
router.register('kardex', KardexViewSet, basename='kardex')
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
        'ptd-trades/',
        PTDTradesAPIView.as_view(),
        name='ptd-trades',
    ),
    path(
        'owned-securities/',
        OwnedSecuritiesListAPIView.as_view(),
        name='owned-securities',
    ),
] + router.urls
