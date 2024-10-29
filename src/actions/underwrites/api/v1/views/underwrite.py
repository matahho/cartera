from rest_framework.mixins import DestroyModelMixin, CreateModelMixin, UpdateModelMixin
from rest_framework.viewsets import GenericViewSet

from actions.underwrites.api.v1.serializers import (
    UnderwriteSerializer,
    UnderwriteUpdateSerializer,
)
from actions.underwrites.models import Underwrite
from portfolios.view_mixins import BasePortfolioViewMixin


class UnderwriteViewSet(
    BasePortfolioViewMixin,
    GenericViewSet,
    CreateModelMixin,
    UpdateModelMixin,
    DestroyModelMixin,
):
    serializer_class = UnderwriteSerializer
    queryset = (
        Underwrite.objects.all()
        .select_related('security')
        .select_related('underlying_asset')
    )
    lookup_field = 'uuid'
    lookup_url_kwarg = 'uuid'

    def get_serializer_class(self):
        if self.action in ['update', 'partial_update']:
            return UnderwriteUpdateSerializer
        return super().get_serializer_class()
