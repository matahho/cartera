from rest_framework.mixins import DestroyModelMixin, UpdateModelMixin, CreateModelMixin
from rest_framework.viewsets import GenericViewSet

from actions.actions_base_view_mixin import ActionBaseViewMixin
from actions.buys.api.v1.serializers import BuySerializer
from actions.buys.models import Buy


class BuyViewSet(
    ActionBaseViewMixin,
    GenericViewSet,
    CreateModelMixin,
    UpdateModelMixin,
    DestroyModelMixin,
):
    serializer_class = BuySerializer
    queryset = Buy.objects.all().select_related('security')
