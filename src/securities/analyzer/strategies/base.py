from itertools import chain
from operator import attrgetter

from django.db.models import Sum, Max

from actions.buys.models import Buy
from actions.models import ActionTypeChoice
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit
from actions.security_withdrawals.models import SecurityWithdrawal
from securities.exceptions import InvalidActionTypeForTargetSecurity


class BaseSecurityPerformanceStrategy:
    query_util = None

    def __init__(self, security, target_datetime, filter_kwargs, actions=None):
        self.security = security
        self.filter_kwargs = filter_kwargs
        self.target_datetime = target_datetime
        self.performance_visitor = None
        self.actions = actions

    def get_queryset(self, start_datetime):
        if self.actions:
            return self._get_queryset_from_cached_qs(start_datetime)
        return self.get_queryset_from_db(start_datetime)

    def get_performance_visitor(self):
        if self.performance_visitor is None:
            self.performance_visitor = self._initialize_performance_visitor()
        return self.performance_visitor

    def _initialize_performance_visitor(self):
        raise NotImplementedError

    def get_queryset_from_db(self, start_datetime):
        if 'portfolio' in self.filter_kwargs:
            return self._get_queryset_from_db_for_a_portfolio(
                self.filter_kwargs['portfolio'],
                last_open_position_datetime=start_datetime,
            )
        return self._get_queryset_from_db_with_kwargs(start_datetime)

    def _get_queryset_from_cached_qs(self, start_datetime):
        actions = []
        for action in self.actions:
            security_attr = self._get_security_attr_from_action(action)
            if not security_attr:
                continue
            action_security_id = getattr(action, f'{security_attr}_id')
            if (
                not start_datetime or action.datetime >= start_datetime
            ) and action_security_id == self.security.id:
                actions.append(action)
        actions = sorted(
            actions,
            key=attrgetter('datetime'),
        )
        return actions

    def _get_security_attr_from_action(self, action) -> str:
        try:
            return self.query_util.get_security_attr_of_action(action)
        except InvalidActionTypeForTargetSecurity:
            return None

    def _get_queryset_from_db_for_a_portfolio(
        self, portfolio, last_open_position_datetime
    ):
        if not last_open_position_datetime:
            return []
        return self.query_util.get_related_actions_for_a_portfolio(
            portfolio,
            [self.security],
            self.target_datetime,
            datetime__gte=last_open_position_datetime,
        )

    def _get_queryset_from_db_with_kwargs(self, start_datetime):
        buy_data = (
            Buy.objects.filter(
                datetime__gte=start_datetime,
                security=self.security,
                datetime__lte=self.target_datetime,
                **self.filter_kwargs,
            )
            .values('datetime')
            .annotate(
                total_value=Sum('total_value'),
                volume=Sum('volume'),
                modified=Max('modified'),
            )
        )
        buys = []
        for item in buy_data:
            buys.append(
                Buy(
                    action_type=ActionTypeChoice.BUY,
                    datetime=item['datetime'],
                    modified=item['modified'],
                    total_value=item['total_value'],
                    volume=item['volume'],
                    portfolio=None,
                    security=self.security,
                )
            )

        sale_data = (
            Sale.objects.filter(
                datetime__gte=start_datetime,
                security=self.security,
                datetime__lte=self.target_datetime,
                **self.filter_kwargs,
            )
            .values('datetime')
            .annotate(
                total_value=Sum('total_value'),
                volume=Sum('volume'),
                modified=Max('modified'),
            )
        )
        sales = []
        for item in sale_data:
            sales.append(
                Sale(
                    action_type=ActionTypeChoice.SALE,
                    datetime=item['datetime'],
                    modified=item['modified'],
                    total_value=item['total_value'],
                    volume=item['volume'],
                    portfolio=None,
                    security=self.security,
                )
            )
        security_deposit_queryset = SecurityDeposit.objects.filter(
            datetime__gte=start_datetime,
            security=self.security,
            datetime__lte=self.target_datetime,
            **self.filter_kwargs,
        )
        security_withdrawal_queryset = SecurityWithdrawal.objects.filter(
            datetime__gte=start_datetime,
            security=self.security,
            datetime__lte=self.target_datetime,
            **self.filter_kwargs,
        )
        actions = sorted(
            chain(
                buys,
                sales,
                security_deposit_queryset,
                security_withdrawal_queryset,
            ),
            key=attrgetter('datetime'),
        )
        return actions
