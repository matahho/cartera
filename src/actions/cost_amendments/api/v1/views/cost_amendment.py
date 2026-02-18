from rest_framework.mixins import CreateModelMixin, UpdateModelMixin, DestroyModelMixin
from rest_framework.viewsets import GenericViewSet

from actions.cost_amendments.api.v1.serializers.serializer import (
    CostAmendmentCreateSerializer,
    CostAmendmentUpdateSerializer,
)
from actions.cost_amendments.models import CostAmendment
from portfolios.view_mixins import BasePortfolioViewMixin


class CostAmendmentViewSet(
    BasePortfolioViewMixin,
    GenericViewSet,
    CreateModelMixin,
    UpdateModelMixin,
    DestroyModelMixin,
):
    serializer_class = CostAmendmentCreateSerializer
    queryset = CostAmendment.objects.all().select_related('security')
    lookup_field = 'uuid'
    lookup_url_kwarg = 'uuid'

    def get_serializer_class(self):
        if self.action in ['update', 'partial_update']:
            return CostAmendmentUpdateSerializer
        return super().get_serializer_class()
