from rest_framework import mixins
from rest_framework.viewsets import GenericViewSet

from actions.stock_right_dismissals.api.v1.serializers import (
    StockRightDismissalCreateSerializer,
    StockRightDismissalUpdateSerializer,
)
from actions.stock_right_dismissals.models import StockRightDismissal
from portfolios.view_mixins import BasePortfolioViewMixin


class StockRightDismissalViewSet(
    BasePortfolioViewMixin,
    GenericViewSet,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
):
    serializer_class = StockRightDismissalCreateSerializer
    queryset = StockRightDismissal.objects.all()
    lookup_field = 'uuid'
    lookup_url_kwarg = 'uuid'

    def get_serializer_class(self):
        if self.action in ['update', 'partial_update']:
            return StockRightDismissalUpdateSerializer
        return super().get_serializer_class()
