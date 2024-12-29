from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.mixins import ListModelMixin, RetrieveModelMixin
from rest_framework.viewsets import GenericViewSet
from commissions.api.v1.serializers import (
    TradeCommissionDetailSerializer,
    TradeCommissionListSerializer,
)
from commissions.models import TradeCommission
from core.paginators import CarteraPageNumberPagination


class TradeCommissionViewSet(GenericViewSet, ListModelMixin, RetrieveModelMixin):
    serializer_class = TradeCommissionListSerializer
    queryset = TradeCommission.objects.all().order_by('start_date')
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['trade_market', 'trade_type', 'asset_type']
    pagination_class = CarteraPageNumberPagination
    lookup_field = 'id'
    lookup_url_kwarg = 'id'

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return TradeCommissionDetailSerializer
        return self.serializer_class
