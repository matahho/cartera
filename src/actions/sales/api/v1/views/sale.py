from rest_framework.mixins import CreateModelMixin, UpdateModelMixin
from rest_framework.viewsets import GenericViewSet

from actions.mixins import DestroyActionWithMeetingSideEffectModelMixin
from actions.sales.api.v1.serializers import SaleCreateSerializer
from actions.sales.api.v1.serializers.sale import SaleUpdateSerializer
from actions.sales.models import Sale
from portfolios.view_mixins import BasePortfolioViewMixin


class SaleViewSet(
    BasePortfolioViewMixin,
    GenericViewSet,
    CreateModelMixin,
    UpdateModelMixin,
    DestroyActionWithMeetingSideEffectModelMixin,
):
    serializer_class = SaleCreateSerializer
    queryset = Sale.objects.all().select_related('security')
    lookup_field = 'uuid'
    lookup_url_kwarg = 'uuid'

    def get_serializer_class(self):
        if self.action in ['update', 'partial_update']:
            return SaleUpdateSerializer
        return super().get_serializer_class()
