from django.urls import path

from accounts.api.v1.views.check_auth import CheckAuth
from accounts.api.v1.views.statistics import PortfolioManagerStatisticsAPIView

app_name = 'v1.accounts'

urlpatterns = [
    path('check-auth/', CheckAuth.as_view(), name='check-auth'),
    path(
        'self/investment-performance/',
        PortfolioManagerStatisticsAPIView.as_view(),
        name='investment-performance',
    ),
]
