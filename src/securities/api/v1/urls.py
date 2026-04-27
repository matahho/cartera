from django.urls import path

from core.routers import NoPutRouter
from securities.api.v1.views.kardex import KardexAPIView
from securities.api.v1.views.options import PortfolioOptionsViewSet
from securities.api.v1.views.owned_securities import OwnedSecuritiesListAPIView
from securities.api.v1.views.ptd_trades import PTDTradesAPIView
from securities.api.v1.views.security_performance import SecurityViewSet
from securities.api.v1.views.value_trend import SecurityValueTrendAPIView
from securities.api.v1.views.volume_trend import SecurityVolumeTrendAPIView

app_name = 'v1.security_performance'

router = NoPutRouter()

router.register('', SecurityViewSet, 'security')

router.register('options', PortfolioOptionsViewSet, basename='options')

urlpatterns = [
    path(
        '<security_id>/value-trend/',
        SecurityValueTrendAPIView.as_view(),
        name='value-trend',
    ),
    path(
        '<security_id>/volume-trend/',
        SecurityVolumeTrendAPIView.as_view(),
        name='volume-trend',
    ),
    path(
        'kardex/',
        KardexAPIView.as_view(),
        name='kardex',
    ),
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
