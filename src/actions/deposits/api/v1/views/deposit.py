from rest_framework.mixins import DestroyModelMixin, UpdateModelMixin, CreateModelMixin
from rest_framework.viewsets import GenericViewSet

from actions.deposits.api.v1.serializers import DepositSerializer
from actions.deposits.models import Deposit
from portfolios.view_mixins import BasePortfolioViewMixin


class DepositViewSet(
    BasePortfolioViewMixin,
    GenericViewSet,
    CreateModelMixin,
    UpdateModelMixin,
    DestroyModelMixin,
):
    serializer_class = DepositSerializer
    queryset = Deposit.objects.all()
    lookup_field = 'uuid'
    lookup_url_kwarg = 'uuid'
