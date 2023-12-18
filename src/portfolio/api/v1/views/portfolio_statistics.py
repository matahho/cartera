from rest_framework.generics import ListAPIView

from portfolio.api.v1.serializers.portfolio_performance import (
    PortfolioPerformanceSerializer,
)
from portfolio.api.v1.serializers.portfolio_statistics import (
    PortfolioStatisticsSerializer,
)
from portfolio.models import PortfolioStatistics
from portfolio.view_mixins import BasePortfolioViewMixin


class PortfolioStatisticsListAPIView(BasePortfolioViewMixin, ListAPIView):
    serializer_class = PortfolioStatisticsSerializer
    queryset = PortfolioStatistics.objects.all().prefetch_related(
        'portfolio__security_aggregations', 'portfolio__security_aggregations__security'
    )


class PerformanceChartListAPIView(BasePortfolioViewMixin, ListAPIView):
    serializer_class = PortfolioPerformanceSerializer
    queryset = PortfolioStatistics.objects.all()
