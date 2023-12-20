from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from portfolios.api.v1.serializers import PortfolioSerializer
from portfolios.api.v1.serializers.portfolio import (
    PortfolioDetailedSerializer,
    AggregatedPortfolioStatisticsSerializer,
)
from portfolios.models import Portfolio


class PortfolioViewSet(ModelViewSet):
    serializer_class = PortfolioSerializer
    lookup_url_kwarg = 'portfolio_uuid'
    lookup_field = 'uuid'

    def get_queryset(self):
        return Portfolio.objects.filter(portfolio_manager=self.request.user)

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return PortfolioDetailedSerializer
        return super().get_serializer_class()

    @action(
        detail=False,
        methods=['get'],
        name='Aggregated Portfolios Statistics',
        url_name='aggregated-statistics',
        url_path='aggregated-statistics',
        serializer_class=AggregatedPortfolioStatisticsSerializer,
    )
    def aggregated_statistics(self, request, *args, **kwargs):
        serializer = self.get_serializer(data={}, *args, **kwargs)
        serializer.is_valid()
        return Response(serializer.data, status=status.HTTP_200_OK)
