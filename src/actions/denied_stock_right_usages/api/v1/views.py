from rest_framework import mixins
from rest_framework.viewsets import GenericViewSet

from actions.mixins import DestroyActionWithMeetingSideEffectModelMixin
from actions.denied_stock_right_usages.api.v1.serializers import (
    DeniedStockRightUsageCreateSerializer,
    DeniedStockRightUsageUpdateSerializer,
)
from actions.denied_stock_right_usages.models import DeniedStockRightUsage
from portfolios.view_mixins import BasePortfolioViewMixin


class DeniedStockRightUsageViewSet(
    BasePortfolioViewMixin,
    GenericViewSet,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    DestroyActionWithMeetingSideEffectModelMixin,
):
    serializer_class = DeniedStockRightUsageCreateSerializer
    queryset = DeniedStockRightUsage.objects.all()
    lookup_field = 'uuid'
    lookup_url_kwarg = 'uuid'

    def get_serializer_class(self):
        if self.action in ['update', 'partial_update']:
            return DeniedStockRightUsageUpdateSerializer
        return super().get_serializer_class()
