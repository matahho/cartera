import logging

from django.db.models import Sum

from actions.buys.models import Buy
from actions.models import ActionTypeChoice
from actions.security_deposits.models import SecurityDeposit
from commissions.commission_calculator import (
    CommissionCalculatorWithCache,
    DEFAULT_COMMISSIONS,
)
from securities.exceptions import CommissionDoesNotExists
from securities.models import Security
from securities.models import SecurityPerformance
from securities.price_v2 import Price

logger = logging.getLogger('django')


class SecurityPerformanceWithDateTime(SecurityPerformance):
    def set_required_data(
        self, datetime, dps, investment_yield, close_price=None, yesterday_price=None
    ):
        price = Price()
        self.datetime = datetime
        self.close_price = close_price or (
            price.get_price_of_security_for_a_date(
                self.security_aggregation.security.enigma_id, datetime.date()
            )
            or Security.SECURITY_NOMINAL_PRICE
        )
        self.yesterday_price = yesterday_price or (
            price.get_yesterday_price_of_security_for_a_date(
                self.security_aggregation.security.enigma_id, datetime.date()
            )
            or Security.SECURITY_NOMINAL_PRICE
        )
        self.dps = dps
        self.investment_yield = investment_yield

    def set_security_with_trade_market(self, security_with_trade_market):
        self.security_with_trade_market = security_with_trade_market

    def set_total_spent(self, total_spent):
        self.total_spent = total_spent

    def _get_sale_commission_rate(self):
        if hasattr(self, '_cached_commission_rate') and self._cached_commission_rate:
            return self._cached_commission_rate
        commission_calculator = CommissionCalculatorWithCache()
        try:
            self._cached_commission_rate = (
                commission_calculator.get_commission_absolute_rate(
                    security_with_trade_market=self.security_with_trade_market,
                    action_type=ActionTypeChoice.SALE,
                    date=self.datetime.date(),
                )
            )
        except CommissionDoesNotExists:
            # logger.error(e, exc_info=True, extra={'combination': e.combination})
            return DEFAULT_COMMISSIONS.get(
                self.security_aggregation.security.security_type,
                DEFAULT_COMMISSIONS['default'],
            )[ActionTypeChoice.SALE]
        return self._cached_commission_rate

    @property
    def value_minus_commission(self) -> int:
        return self.value * (1 - self._get_sale_commission_rate())

    @property
    def value(self) -> int:
        return self.security_aggregation.total_volume * (self.close_price)

    @property
    def break_even_price(self) -> int:
        return round(self.cost_per_share / (1 - self._get_sale_commission_rate()))

    @property
    def held_security_profit(self) -> int:
        return self.value_minus_commission - self.cost

    @property
    def profit_from_held_securities_percentage(self) -> float:
        return (self.held_security_profit / self.cost * 100) if self.cost != 0 else 0

    @property
    def sold_value_minus_commission(self) -> int:
        return int(self.sold_value * (1 - self._get_sale_commission_rate()))

    @property
    def profit_from_sold_securities(self) -> int:
        return self.sold_value_minus_commission - (
            self.cost_per_share * self.sold_volume
        )

    @property
    def total_profit(self) -> int:
        return (
            self.profit_from_sold_securities
            + self.held_security_profit
            + self.dps
            + self.investment_yield
        )

    @property
    def sold_value_minus_commission_since_start(self) -> int:
        return int(self.sold_value_since_start * (1 - self._get_sale_commission_rate()))

    @property
    def profit_from_sold_securities_minus_commission_since_start(self) -> int:
        if not hasattr(self, 'total_spent'):
            bought_value = (
                Buy.objects.filter(
                    portfolio=self.security_aggregation.portfolio,
                    security=self.security_aggregation.security,
                    datetime__lte=self.datetime,
                ).aggregate(total_spent=Sum('total_value'))['total_spent']
                or 0
            )

            deposit_value = (
                SecurityDeposit.objects.filter(
                    portfolio=self.security_aggregation.portfolio,
                    security=self.security_aggregation.security,
                    datetime__lte=self.datetime,
                ).aggregate(total_spent=Sum('total_paid_amount'))['total_spent']
                or 0
            )

            self.total_spent = bought_value + deposit_value
        return (
            self.value_minus_commission
            + self.sold_value_since_start
            - self.total_spent
            - self.held_security_profit
        )

    @property
    def total_profit_since_start(self) -> int:
        return (
            self.held_security_profit
            + self.profit_from_sold_securities_minus_commission_since_start
            + self.dps
            + self.investment_yield
        )

    @property
    def today_profit(self) -> int:
        return (
            self.value - (self.security_aggregation.total_volume * self.yesterday_price)
        ) * (1 - self._get_sale_commission_rate())

    @property
    def total_profit_percentage(self) -> float:
        return (
            self.total_profit_since_start / self.total_spent if self.total_spent else 0
        )

    class Meta:
        proxy = True
