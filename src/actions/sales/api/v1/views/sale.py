from rest_framework.mixins import DestroyModelMixin, UpdateModelMixin, CreateModelMixin
from rest_framework.viewsets import GenericViewSet

from actions.actions_base_view_mixin import ActionBaseViewMixin
from actions.sales.api.v1.serializers import SaleSerializer
from actions.sales.models import Sale


class SaleViewSet(
    ActionBaseViewMixin,
    GenericViewSet,
    CreateModelMixin,
    UpdateModelMixin,
    DestroyModelMixin,
):
    serializer_class = SaleSerializer
    queryset = Sale.objects.all().select_related('security')
