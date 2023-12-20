from rest_framework.mixins import CreateModelMixin, UpdateModelMixin, DestroyModelMixin
from rest_framework.viewsets import GenericViewSet

from actions.withdrawals.api.v1.serializers import WithdrawalSerializer
from actions.withdrawals.models import Withdrawal
from portfolios.view_mixins import BasePortfolioViewMixin


class WithdrawalViewSet(
    BasePortfolioViewMixin,
    GenericViewSet,
    CreateModelMixin,
    UpdateModelMixin,
    DestroyModelMixin,
):
    serializer_class = WithdrawalSerializer
    queryset = Withdrawal.objects.all()
    lookup_field = 'uuid'
    lookup_url_kwarg = 'uuid'
