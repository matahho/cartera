from django.urls import path
from rest_framework.routers import SimpleRouter

from portfolio.api.v1.views import PortfolioViewSet
from portfolio.api.v1.views.portfolio_statistics import PortfolioStatisticsListAPIView

app_name = 'v1.portfolio'

router = SimpleRouter()

router.register('', PortfolioViewSet, 'portfolio')

urlpatterns = [
    path(
        '<portfolio_uuid>/statistics/',
        PortfolioStatisticsListAPIView.as_view(),
        name='statistics',
    ),
] + router.urls
