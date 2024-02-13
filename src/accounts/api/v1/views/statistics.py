from rest_framework.generics import RetrieveAPIView, ListAPIView

from accounts.api.v1.serializers import (
    PortfolioManagerStatisticsSerializer,
    PortfolioManagerPerformanceSerializer,
)
from accounts.models import PortfolioManagerStatistics


class PortfolioManagerStatisticsAPIView(RetrieveAPIView):
    serializer_class = PortfolioManagerStatisticsSerializer
    queryset = PortfolioManagerStatistics.objects.all()

    def get_object(self):
        return (
            PortfolioManagerStatistics.objects.filter(
                portfolio_manager=self.request.user
            )
            .order_by('-date')
            .first()
        )


class PortfolioManagerPerformanceChartListAPIView(ListAPIView):
    queryset = PortfolioManagerStatistics.objects.all()
    serializer_class = PortfolioManagerPerformanceSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        return qs.filter(portfolio_manager=self.request.user)
