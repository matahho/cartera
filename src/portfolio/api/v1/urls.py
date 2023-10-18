from django.urls import path, include
from rest_framework.routers import SimpleRouter

from portfolio.api.v1.views import PortfolioViewSet
from portfolio.api.v1.views.portfolio_statistics import (
    PortfolioStatisticsListAPIView,
    PerformanceChartListAPIView,
)

app_name = 'v1.portfolio'

router = SimpleRouter()

router.register('', PortfolioViewSet, 'portfolio')

urlpatterns = [
    path(
        '<uuid:portfolio_uuid>/statistics/',
        PortfolioStatisticsListAPIView.as_view(),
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
] + router.urls
