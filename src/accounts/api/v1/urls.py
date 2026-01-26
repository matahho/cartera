from django.urls import path, include

from accounts.api.v1.views.actions import AllPortfolioManagerActionsListAPIView
from accounts.api.v1.views.check_auth import CheckAuth
from accounts.api.v1.views.options import PortfolioManagerOptionsAPIView
from accounts.api.v1.views.receivables import PortfolioManagerReceivablesListAPIView
from accounts.api.v1.views.securities import PortfolioManagerSecurityAPIView
from accounts.api.v1.views.statistics import (
    PortfolioManagerStatisticsAPIView,
    PortfolioManagerPerformanceChartListAPIView,
)
from portfolios.api.v1.views.portfolio_summary import UserPortfoliosListAPIView


app_name = 'v1.accounts'


urlpatterns = [
    path('check-auth/', CheckAuth.as_view(), name='check-auth'),
    path(
        'self/investment-statistics/',
        PortfolioManagerStatisticsAPIView.as_view(),
        name='investment-statistics',
    ),
    path(
        'self/securities/options/',
        PortfolioManagerOptionsAPIView.as_view(),
        name='options',
    ),
    path(
        'self/securities/',
        PortfolioManagerSecurityAPIView.as_view(),
        name='securities',
    ),
    path(
        'self/receivables/',
        PortfolioManagerReceivablesListAPIView.as_view(),
        name='receivables',
    ),
    path(
        'self/actions/',
        AllPortfolioManagerActionsListAPIView.as_view(),
        name='actions-list',
    ),
    path(
        'self/performance-chart/',
        PortfolioManagerPerformanceChartListAPIView.as_view(),
        name='performance-chart',
    ),
    path(
        'self/notifications/',
        include('notifications.api.v1.urls', 'notifications'),
        name='notifications',
    ),
    path(
        '<str:enigma_id>/portfolios/',
        UserPortfoliosListAPIView.as_view(),
        name='user-portfolios',
    ),
]
