from django.urls import path, include
from rest_framework.routers import SimpleRouter

from portfolios.api.v1.views import PortfolioViewSet
from portfolios.api.v1.views.portfolio_statistics import (
    PortfolioStatisticsAPIView,
    PerformanceChartListAPIView,
)

app_name = 'v1.portfolio'

router = SimpleRouter()

router.register('', PortfolioViewSet, 'portfolio')

urlpatterns = [
    path(
        '<uuid:portfolio_uuid>/statistics/',
        PortfolioStatisticsAPIView.as_view(),
        name='statistics',
    ),
    path(
        '<uuid:portfolio_uuid>/deposit/',
        include('actions.deposits.api.v1.urls', namespace='deposit'),
    ),
    path(
        '<uuid:portfolio_uuid>/withdrawal/',
        include('actions.withdrawals.api.v1.urls', namespace='withdrawal'),
    ),
    path(
        '<uuid:portfolio_uuid>/buy/',
        include('actions.buys.api.v1.urls', namespace='buy'),
    ),
    path(
        '<uuid:portfolio_uuid>/sale/',
        include('actions.sales.api.v1.urls', namespace='sale'),
    ),
    path(
        '<uuid:portfolio_uuid>/performance-chart/',
        PerformanceChartListAPIView.as_view(),
        name='performance',
    ),
    path(
        '<uuid:portfolio_uuid>/securities/',
        include('securities.api.v1.urls', namespace='securities'),
    ),
] + router.urls
