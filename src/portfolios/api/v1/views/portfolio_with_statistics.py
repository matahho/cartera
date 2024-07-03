from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.generics import ListAPIView

from accounts.permissions import HasCarteraAccess
from portfolios.api.v1.filters.portfolio import PortfolioFilter
from portfolios.api.v1.serializers.portfolio import PortfolioWithStatisticsSerializer
from portfolios.models import Portfolio


class PortfolioWithStatisticsListAPIView(ListAPIView):
    serializer_class = PortfolioWithStatisticsSerializer
    permission_classes = [HasCarteraAccess]
    filter_backends = [DjangoFilterBackend]
    filterset_class = PortfolioFilter

    def get_queryset(self):
        return Portfolio.objects.filter(portfolio_manager=self.request.user)
