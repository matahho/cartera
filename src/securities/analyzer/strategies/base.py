from itertools import chain
from operator import attrgetter

from actions.buys.models import Buy
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit
from actions.security_withdrawals.models import SecurityWithdrawal


class BaseStrategy:
    def __init__(
        self,
        security,
        target_datetime,
        filter_kwargs,
    ):
        self.security = security
        self.filter_kwargs = filter_kwargs
        self.target_datetime = target_datetime
        self.performance_visitor = None

    def get_queryset(self, last_opened_position_datetime):
        buy_queryset = Buy.objects.filter(
            datetime__gte=last_opened_position_datetime,
            security=self.security,
            datetime__lte=self.target_datetime,
            **self.filter_kwargs
        )
        sale_queryset = Sale.objects.filter(
            datetime__gte=last_opened_position_datetime,
            security=self.security,
            datetime__lte=self.target_datetime,
            **self.filter_kwargs
        )
        security_deposit_queryset = SecurityDeposit.objects.filter(
            datetime__gte=last_opened_position_datetime,
            security=self.security,
            datetime__lte=self.target_datetime,
            **self.filter_kwargs
        )
        security_withdrawal_queryset = SecurityWithdrawal.objects.filter(
            datetime__gte=last_opened_position_datetime,
            security=self.security,
            datetime__lte=self.target_datetime,
            **self.filter_kwargs
        )
        actions = sorted(
            chain(
                buy_queryset,
                sale_queryset,
                security_deposit_queryset,
                security_withdrawal_queryset,
            ),
            key=attrgetter('datetime'),
        )
        return actions

    def get_performance_visitor(self):
        if self.performance_visitor is None:
            self.performance_visitor = self._initialize_performance_visitor()
        return self.performance_visitor

    def _initialize_performance_visitor(self):
        raise NotImplementedError
