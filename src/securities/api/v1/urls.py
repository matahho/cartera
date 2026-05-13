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

urlpatterns = [
    path(
        '<security_id>/value-trend/',
        SecurityValueTrendViewSet.as_view({'get': 'list'}),
        name='value-trend',
    ),
    path(
        '<security_id>/value-trend/excel-export/',
        SecurityValueTrendViewSet.as_view({'get': 'excel_export'}),
        name='value-trend-excel',
    ),
    path(
        '<security_id>/value-trend/pdf-export/',
        SecurityValueTrendViewSet.as_view({'get': 'pdf_export'}),
        name='value-trend-pdf',
    ),
    path(
        '<security_id>/volume-trend/',
        SecurityVolumeTrendViewSet.as_view({'get': 'list'}),
        name='volume-trend',
    ),
    path(
        '<security_id>/volume-trend/excel-export/',
        SecurityVolumeTrendViewSet.as_view({'get': 'excel_export'}),
        name='volume-trend-excel',
    ),
    path(
        '<security_id>/volume-trend/pdf-export/',
        SecurityVolumeTrendViewSet.as_view({'get': 'pdf_export'}),
        name='volume-trend-pdf',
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
