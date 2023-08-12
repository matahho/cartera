from rest_framework.viewsets import GenericViewSet
from rest_framework.mixins import CreateModelMixin, UpdateModelMixin, DestroyModelMixin

from transactions.api.v1.serializers import TradeSerializer
from transactions.models import Trade


class TradeViewSet(
    CreateModelMixin, UpdateModelMixin, DestroyModelMixin, GenericViewSet
):
    serializer_class = TradeSerializer

    def get_queryset(self):
        return Trade.objects.filter(portfolio__user_id=self.request.user.id)
