from rest_framework import mixins
from rest_framework.viewsets import GenericViewSet

from actions.receivable_transfers.api.v1.serializers import ReceivableTransferSerializer
from actions.receivable_transfers.models import ReceivableTransfer
from portfolios.view_mixins import BasePortfolioViewMixin


class ReceivableTransferViewSet(
    BasePortfolioViewMixin,
    GenericViewSet,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
):
    serializer_class = ReceivableTransferSerializer
    queryset = ReceivableTransfer.objects.all()
    lookup_field = 'uuid'
    lookup_url_kwarg = 'uuid'
