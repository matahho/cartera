from rest_framework import mixins
from rest_framework.viewsets import GenericViewSet

from actions.mixins import DestroyActionWithMeetingSideEffectModelMixin
from actions.stock_right_usages.api.v1.serializers import (
    StockRightUsageCreateSerializer,
    StockRightUsageUpdateSerializer,
)
from actions.stock_right_usages.models import StockRightUsage
from portfolios.view_mixins import BasePortfolioViewMixin


class StockRightUsageViewSet(
    BasePortfolioViewMixin,
    GenericViewSet,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    DestroyActionWithMeetingSideEffectModelMixin,
):
    serializer_class = StockRightUsageCreateSerializer
    queryset = StockRightUsage.objects.all()
    lookup_field = 'uuid'
    lookup_url_kwarg = 'uuid'

    def get_serializer_class(self):
        if self.action in ['update', 'partial_update']:
            return StockRightUsageUpdateSerializer
        return super().get_serializer_class()
