from rest_framework.mixins import DestroyModelMixin, UpdateModelMixin, CreateModelMixin
from rest_framework.viewsets import GenericViewSet

from actions.action_base_view_mixin import ActionBaseViewMixin
from actions.deposits.api.v1.serializers import DepositSerializer
from actions.deposits.models import Deposit


class DepositViewSet(
    ActionBaseViewMixin,
    GenericViewSet,
    CreateModelMixin,
    UpdateModelMixin,
    DestroyModelMixin,
):
    serializer_class = DepositSerializer
    queryset = Deposit.objects.all()
