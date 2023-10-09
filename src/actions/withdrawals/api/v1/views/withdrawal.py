from rest_framework.mixins import CreateModelMixin, UpdateModelMixin, DestroyModelMixin
from rest_framework.viewsets import GenericViewSet

from actions.action_base_view_mixin import ActionBaseViewMixin
from actions.withdrawals.api.v1.serializers import WithdrawalSerializer
from actions.withdrawals.models import Withdrawal


class WithdrawalViewSet(
    ActionBaseViewMixin,
    GenericViewSet,
    CreateModelMixin,
    UpdateModelMixin,
    DestroyModelMixin,
):
    serializer_class = WithdrawalSerializer
    queryset = Withdrawal.objects.all()
