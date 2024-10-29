from itertools import chain
from operator import attrgetter
from actions.buys.models import Buy
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit
from actions.security_withdrawals.models import SecurityWithdrawal
from actions.underwrites.models import Underwrite


class BaseSecurityPerformanceStrategy:
    def __init__(self, security, target_datetime, filter_kwargs, actions=None):
        self.security = security
        self.filter_kwargs = filter_kwargs
        self.target_datetime = target_datetime
        self.performance_visitor = None
        self.actions = actions

    def get_queryset(self, last_opened_position_datetime):
        if self.actions:
            return self._get_queryset_from_cached_qs(last_opened_position_datetime)
        return self.get_queryset_from_db(last_opened_position_datetime)

    def get_performance_visitor(self):
        if self.performance_visitor is None:
            self.performance_visitor = self._initialize_performance_visitor()
        return self.performance_visitor

    def _initialize_performance_visitor(self):
        raise NotImplementedError

    def get_queryset_from_db(self, last_opened_position_datetime):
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
        underwrite_queryset = Underwrite.objects.filter(
            datetime__gte=last_opened_position_datetime,
            underlying_asset=self.security,
            datetime__lte=self.target_datetime,
            **self.filter_kwargs
        )
        actions = sorted(
            chain(
                buy_queryset,
                sale_queryset,
                security_deposit_queryset,
                security_withdrawal_queryset,
                underwrite_queryset,
            ),
            key=attrgetter('datetime'),
        )
        return actions

    def _get_queryset_from_cached_qs(self, last_opened_position_datetime):
        actions = []
        for action in self.actions:
            if (
                not last_opened_position_datetime
                or action.datetime >= last_opened_position_datetime
            ) and action.security_id == self.security.id:
                actions.append(action)
        actions = sorted(
            actions,
            key=attrgetter('datetime'),
        )
        return actions
