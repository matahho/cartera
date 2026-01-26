from rest_framework import mixins
from rest_framework.viewsets import GenericViewSet

from actions.receivable_transfers.api.v1.serializers import (
    ReceivableTransferCreateSerializer,
    ReceivableTransferUpdateSerializer,
)
from actions.receivable_transfers.models import ReceivableTransfer
from portfolios.view_mixins import BasePortfolioViewMixin


class ReceivableTransferViewSet(
    BasePortfolioViewMixin,
    GenericViewSet,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
):
    serializer_class = ReceivableTransferCreateSerializer
    queryset = ReceivableTransfer.objects.all()
    lookup_field = 'uuid'
    lookup_url_kwarg = 'uuid'

    def get_serializer_class(self):
        if self.action in ['update', 'partial_update']:
            return ReceivableTransferUpdateSerializer
        return super().get_serializer_class()
