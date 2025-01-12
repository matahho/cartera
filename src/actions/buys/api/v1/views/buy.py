from rest_framework.mixins import CreateModelMixin, UpdateModelMixin
from rest_framework.viewsets import GenericViewSet

from actions.buys.api.v1.serializers import BuyCreateSerializer
from actions.buys.api.v1.serializers.buy import BuyUpdateSerializer
from actions.buys.models import Buy
from actions.mixins import DestroyActionWithMeetingSideEffectModelMixin
from portfolios.view_mixins import BasePortfolioViewMixin


class BuyViewSet(
    BasePortfolioViewMixin,
    GenericViewSet,
    CreateModelMixin,
    UpdateModelMixin,
    DestroyActionWithMeetingSideEffectModelMixin,
):
    serializer_class = BuyCreateSerializer
    queryset = Buy.objects.all().select_related('security')
    lookup_field = 'uuid'
    lookup_url_kwarg = 'uuid'

    def get_serializer_class(self):
        if self.action in ['update', 'partial_update']:
            return BuyUpdateSerializer
        return super().get_serializer_class()

    def perform_destroy(self, instance):
        from actions.underwrites.utils import reapply_underwrites_side_effect

        super().perform_destroy(instance=instance)
        reapply_underwrites_side_effect(instance)
