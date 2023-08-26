from rest_framework.viewsets import GenericViewSet
from rest_framework.mixins import CreateModelMixin, UpdateModelMixin, DestroyModelMixin

from transactions.api.v1.serializers import (
    TradeSerializer,
    UpdateTradeSerializer
)
from transactions.models import Trade


class TradeViewSet(
    CreateModelMixin, UpdateModelMixin, DestroyModelMixin, GenericViewSet
):
    def get_serializer_class(self):
        if self.request.method == 'PUT':
            return UpdateTradeSerializer
        else:
            return TradeSerializer

    def get_queryset(self):
        return Trade.objects.filter(portfolio__user_id=self.request.user.id)
