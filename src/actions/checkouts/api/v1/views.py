from rest_framework.generics import DestroyAPIView

from actions.checkouts.models import CheckoutAndWithdrawal, CheckoutAndDeposit
from portfolios.view_mixins import BasePortfolioViewMixin


class CheckoutAndWithdrawalDeleteAPIView(BasePortfolioViewMixin, DestroyAPIView):
    queryset = CheckoutAndWithdrawal.objects.all()
    lookup_url_kwarg = 'uuid'
    lookup_field = 'uuid'


class CheckoutAndDepositDeleteAPIView(BasePortfolioViewMixin, DestroyAPIView):
    queryset = CheckoutAndDeposit.objects.all()
    lookup_url_kwarg = 'uuid'
    lookup_field = 'uuid'
