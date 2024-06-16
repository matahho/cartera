from itertools import chain
from operator import attrgetter

from actions.buys.models import Buy
from actions.capital_raise.models import CapitalRaise
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit
from actions.security_withdrawals.models import SecurityWithdrawal
from actions.stock_right_usages.models import StockRightUsage
from securities import price
from securities.visitors import SecurityPerformanceActionVisitor


class SecurityAnalyzer:
    def __init__(
        self,
        target_datetime,
        security,
        portfolio,
        visitor_class=SecurityPerformanceActionVisitor,
    ):
        self.visitor_class = visitor_class
        self.target_datetime = target_datetime
        self.security = security
        self.portfolio = portfolio
        self.cost = None
        self.sold_value = None
        self.sold_volume = None
        self.volume = None

    def calculate_all(self):
        last_opened_position_datetime = (
            self.get_last_opened_position_on_security_datetime()
        )
        buy_queryset = []
        sale_queryset = []
        capital_raise_queryset = []
        security_deposit_queryset = []
        stock_right_usage_queryset = []
        security_withdrawal_queryset = []
        if last_opened_position_datetime:
            buy_queryset = Buy.objects.filter(
                datetime__gte=last_opened_position_datetime,
                security=self.security,
                portfolio=self.portfolio,
                datetime__lte=self.target_datetime,
            )
            sale_queryset = Sale.objects.filter(
                datetime__gte=last_opened_position_datetime,
                security=self.security,
                portfolio=self.portfolio,
                datetime__lte=self.target_datetime,
            )
            capital_raise_queryset = CapitalRaise.objects.filter(
                datetime__gte=last_opened_position_datetime,
                security=self.security,
                portfolio=self.portfolio,
                datetime__lte=self.target_datetime,
            )
            security_deposit_queryset = SecurityDeposit.objects.filter(
                datetime__gte=last_opened_position_datetime,
                security=self.security,
                portfolio=self.portfolio,
                datetime__lte=self.target_datetime,
            )
            security_withdrawal_queryset = SecurityWithdrawal.objects.filter(
                datetime__gte=last_opened_position_datetime,
                security=self.security,
                portfolio=self.portfolio,
                datetime__lte=self.target_datetime,
            )
            stock_right_usage_queryset = StockRightUsage.objects.filter(
                datetime__gte=last_opened_position_datetime,
                original_security=self.security,
                portfolio=self.portfolio,
                datetime__lte=self.target_datetime,
            )

        actions = sorted(
            chain(
                buy_queryset,
                sale_queryset,
                capital_raise_queryset,
                security_deposit_queryset,
                security_withdrawal_queryset,
                stock_right_usage_queryset,
            ),
            key=attrgetter('datetime'),
        )
        security_performance_visitor = self.visitor_class()
        for action in actions:
            action.accept(security_performance_visitor)

        self.cost = security_performance_visitor.cost
        self.sold_volume = security_performance_visitor.sold_volume
        self.sold_value = security_performance_visitor.sold_value
        self.volume = security_performance_visitor.volume

    def get_last_opened_position_on_security_datetime(self):
        from securities.models import SecurityChange

        security_changes = (
            SecurityChange.objects.filter(
                security=self.security,
                portfolio=self.portfolio,
                datetime__lte=self.target_datetime,
            )
            .order_by('datetime')
            .select_related('action')
        )

        last_buy_security_changes = list()
        volume_change = 0
        for security_change in security_changes:
            volume_change += security_change.volume_change
            last_buy_security_changes.append(security_change)
            if volume_change == 0:
                last_buy_security_changes.clear()

        if not last_buy_security_changes:
            return

        return last_buy_security_changes[0].datetime

    @property
    def value(self):
        return self.volume * price.get_price_of_security_for_a_date(
            self.security.enigma_id, self.target_datetime.date()
        )
