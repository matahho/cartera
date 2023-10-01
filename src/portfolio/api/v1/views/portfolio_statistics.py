from rest_framework.generics import ListAPIView

from portfolio.api.permissions import IsManagerOfThePortfolio
from portfolio.api.v1.serializers.portfolio_statistics import (
    PortfolioStatisticsSerializer,
)
from portfolio.models import PortfolioStatistics, Portfolio


class PortfolioStatisticsListAPIView(ListAPIView):
    serializer_class = PortfolioStatisticsSerializer
    permission_classes = [IsManagerOfThePortfolio]
    lookup_url_kwarg = 'portfolio_uuid'

    def get_queryset(self):
        portfolio = Portfolio.objects.get(uuid=self.kwargs[self.lookup_url_kwarg])
        self.check_object_permissions(request=self.request, obj=portfolio)
        return PortfolioStatistics.objects.filter(portfolio=portfolio)
