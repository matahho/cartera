from itertools import chain
from operator import attrgetter

from django.db.models import Sum, Max

from actions.buys.models import Buy
from actions.models import ActionTypeChoice
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit
from actions.security_withdrawals.models import SecurityWithdrawal
from securities.exceptions import InvalidActionTypeForTargetSecurity
from securities.security_performance import SecurityPerformance


class BaseSecurityPerformanceStrategy:
    query_util = None
    visitor_class = None

    def __init__(self, security, target_datetime, filter_kwargs, actions=None):
        self.security = security
        self.filter_kwargs = filter_kwargs
        self.target_datetime = target_datetime
        self.performance_visitor = None
        self.actions = actions

    def get_queryset(self):
        if self.actions:
            return self._get_queryset_from_cached_qs()
        return self.get_queryset_from_db()

    def get_performance_visitor(self):
        if self.performance_visitor is None:
            self.performance_visitor = self._initialize_performance_visitor()
        return self.performance_visitor

    def get_queryset_from_db(self):
        if 'portfolio' in self.filter_kwargs:
            return self._get_queryset_from_db_for_a_portfolio(
                self.filter_kwargs['portfolio'],
            )
        return self._get_queryset_from_db_with_kwargs()

    def _get_queryset_from_cached_qs(self):
        actions = []
        for action in self.actions:
            security_attr = self._get_security_attr_from_action(action)
            if not security_attr:
                continue
            action_security_id = getattr(action, f'{security_attr}_id')
            if action_security_id == self.security.id:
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

    def _get_queryset_from_db_for_a_portfolio(self, portfolio):
        return self.query_util.get_related_actions_for_a_portfolio(
            portfolio,
            [self.security],
            self.target_datetime,
        )

    def _get_queryset_from_db_with_kwargs(self):
        buy_data = (
            Buy.objects.filter(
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
            security=self.security,
            datetime__lte=self.target_datetime,
            **self.filter_kwargs,
        )
        security_withdrawal_queryset = SecurityWithdrawal.objects.filter(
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

    def _initialize_performance_visitor(self):
        portfolio = self.filter_kwargs.get('portfolio')
        security_with_trade_market = self.security

        return self.visitor_class(
            self.filter_kwargs,
            security_performance=SecurityPerformance(
                portfolio=portfolio,
                security_with_trade_market=security_with_trade_market,
                target_datetime=self.target_datetime,
            ),
        )
