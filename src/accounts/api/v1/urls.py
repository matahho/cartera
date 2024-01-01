from django.urls import path

from accounts.api.v1.views.check_auth import CheckAuth
from accounts.api.v1.views.statistics import PortfolioManagerStatisticsAPIView
from accounts.api.v1.views.securities import PortfolioManagerSecurityAPIView

app_name = 'v1.accounts'

urlpatterns = [
    path('check-auth/', CheckAuth.as_view(), name='check-auth'),
    path(
        'self/investment-statistics/',
        PortfolioManagerStatisticsAPIView.as_view(),
        name='investment-statistics',
    ),
    path(
        'self/securities/',
        PortfolioManagerSecurityAPIView.as_view(),
        name='securities',
    ),
]
