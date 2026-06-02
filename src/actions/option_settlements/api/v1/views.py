from rest_framework import mixins
from rest_framework.viewsets import GenericViewSet

from actions.mixins import DestroyActionWithMeetingSideEffectModelMixin
from actions.option_settlements.api.v1.serializers import (
    LongOptionSettlementCreateSerializer,
    ShortOptionSettlementCreateSerializer,
)
from actions.option_settlements.api.v1.serializers.update_serializers import (
    LongOptionSettlementUpdateSerializer,
    ShortOptionSettlementUpdateSerializer,
)
from actions.option_settlements.models import OptionSettlement
from portfolios.view_mixins import BasePortfolioViewMixin


class OptionSettlementBaseAPIView(
    BasePortfolioViewMixin,
    GenericViewSet,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    DestroyActionWithMeetingSideEffectModelMixin,
):
    queryset = OptionSettlement.objects.all()
    lookup_field = 'uuid'
    lookup_url_kwarg = 'uuid'
    update_serializer_class = None

    def get_serializer_class(self):
        if self.action in ['update', 'partial_update']:
            return self.update_serializer_class
        return super().get_serializer_class()


class LongSettlementAPIView(OptionSettlementBaseAPIView):
    update_serializer_class = LongOptionSettlementUpdateSerializer
    serializer_class = LongOptionSettlementCreateSerializer


class ShortSettlementAPIView(OptionSettlementBaseAPIView):
    update_serializer_class = ShortOptionSettlementUpdateSerializer
    serializer_class = ShortOptionSettlementCreateSerializer
