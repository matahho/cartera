from rest_framework.viewsets import GenericViewSet
from rest_framework.mixins import CreateModelMixin, UpdateModelMixin, DestroyModelMixin

from transactions.api.v1.serializers import (
    CashSerializer,
    UpdateCashSerializer
)
from transactions.models import Cash


class CashViewSet(
    GenericViewSet, CreateModelMixin, UpdateModelMixin, DestroyModelMixin
):
    def get_serializer_class(self):
        if self.request.method == 'PUT':
            return UpdateCashSerializer
        else:
            return CashSerializer

    def get_queryset(self):
        return Cash.objects.filter(portfolio__user_id=self.request.user.id)
