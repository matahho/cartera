from itertools import chain
from operator import attrgetter

from actions.buys.models import Buy
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit
from actions.security_withdrawals.models import SecurityWithdrawal


class BaseSecurityPerformanceStrategy:
    def __init__(self, security, target_datetime, filter_kwargs, base_actions_qs=None):
        self.security = security
        self.filter_kwargs = filter_kwargs
        self.target_datetime = target_datetime
        self.performance_visitor = None
        self.base_action_qs = base_actions_qs

    def get_queryset(self, last_opened_position_datetime):
        if self.base_action_qs:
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

    def _get_queryset_from_cached_qs(self, last_opened_position_datetime):
        actions = []
        for item in self.base_action_qs:
            instance = item.get_subclass_related_instance()
            if (
                not last_opened_position_datetime
                or instance.datetime >= last_opened_position_datetime
            ) and instance.security_id == self.security.id:
                actions.append(instance)
        actions = sorted(
            actions,
            key=attrgetter('datetime'),
        )
        return actions
