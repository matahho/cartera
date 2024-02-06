from rest_framework.generics import DestroyAPIView
from rest_framework.mixins import DestroyModelMixin, UpdateModelMixin
from rest_framework.viewsets import GenericViewSet

from actions.checkouts.models import CheckoutAndWithdrawal, CheckoutAndDeposit
from actions.checkouts.serializers import CheckoutAndWithdrawalSerializer
from portfolios.view_mixins import BasePortfolioViewMixin


class CheckoutAndWithdrawalViewSet(GenericViewSet, DestroyModelMixin, UpdateModelMixin):
    queryset = CheckoutAndWithdrawal.objects.all()
    lookup_url_kwarg = 'uuid'
    lookup_field = 'uuid'
    serializer_class = CheckoutAndWithdrawalSerializer


class CheckoutAndDepositDeleteAPIView(BasePortfolioViewMixin, DestroyAPIView):
    queryset = CheckoutAndDeposit.objects.all()
    lookup_url_kwarg = 'uuid'
    lookup_field = 'uuid'
