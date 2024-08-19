from rest_framework.mixins import DestroyModelMixin, UpdateModelMixin
from rest_framework.viewsets import GenericViewSet

from actions.checkouts.models import CheckoutAndWithdrawal, CheckoutAndDeposit
from actions.checkouts.api.v1.serializers import (
    CheckoutAndWithdrawalSerializer,
    CheckoutAndDepositSerializer,
)
from portfolios.view_mixins import BasePortfolioViewMixin


class CheckoutAndWithdrawalViewSet(
    BasePortfolioViewMixin, GenericViewSet, DestroyModelMixin, UpdateModelMixin
):
    queryset = CheckoutAndWithdrawal.objects.all()
    lookup_url_kwarg = 'uuid'
    lookup_field = 'uuid'
    serializer_class = CheckoutAndWithdrawalSerializer


class CheckoutAndDepositViewSet(
    BasePortfolioViewMixin, GenericViewSet, DestroyModelMixin, UpdateModelMixin
):
    queryset = CheckoutAndDeposit.objects.all()
    lookup_url_kwarg = 'uuid'
    lookup_field = 'uuid'
    serializer_class = CheckoutAndDepositSerializer
