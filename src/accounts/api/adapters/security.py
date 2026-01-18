from functools import cached_property

from django.utils import timezone

from securities.models import SecurityChange, SecurityWithTradeMarket
from securities.models.security_performance_with_datetime import (
    SecurityPerformanceWithDateTime,
)
from securities.performance_utils import get_security_performance_for_a_datetime


class PortfolioManagerSecurityAdapter:
    def __init__(self, portfolio_manager, security, target_datetime=None):
        self.security = security
        self.portfolio_manager = portfolio_manager
        self.target_datetime = target_datetime
        self.performances = self._generate_performances(self.target_datetime)
        self.aggregated_performance = AggregatedPerformanceAdapter(
            self.performances, self.security
        )

    def _generate_performances(self, target_datetime):
        if target_datetime is None:
            performances = SecurityPerformanceWithDateTime.objects.filter(
                security_aggregation__security=self.security,
                security_aggregation__portfolio__portfolio_manager=self.portfolio_manager,
            ).select_related('security_aggregation')
            for item in performances:
                security_with_trade_market = SecurityWithTradeMarket.objects.get(
                    id=item.security_aggregation.security_id
                )
                item.set_security_with_trade_market(security_with_trade_market)
                item.set_datetime(timezone.now())
            return performances
        security_changes = SecurityChange.objects.filter(
            datetime__lte=target_datetime,
            portfolio__portfolio_manager=self.portfolio_manager,
            security=self.security,
        ).distinct('security', 'portfolio')
        return [
            get_security_performance_for_a_datetime(
                portfolio=item.portfolio,
                security_with_trade_market=SecurityWithTradeMarket.objects.get(
                    id=item.security_id
                ),
                datetime=target_datetime,
            )
            for item in security_changes
        ]


class AggregatedPerformanceAdapter:
    def __init__(self, performances, security):
        self.performances = performances
        self.security = security

    @property
    def cost(self):
        return sum(performance.cost for performance in self.performances)

    @property
    def sold_volume(self):
        return sum(performance.sold_volume for performance in self.performances)

    @property
    def value_minus_commission(self):
        return sum(
            performance.value_minus_commission for performance in self.performances
        )

    @property
    def value(self):
        return sum(performance.value for performance in self.performances)

    @property
    def cost_per_share(self):
        total_cost = sum(performance.cost for performance in self.performances)
        total_volume = sum(
            performance.security_aggregation.total_volume
            for performance in self.performances
        )
        return total_cost / total_volume if total_volume > 0 else 0

    @property
    def today_profit(self):
        return sum(performance.today_profit for performance in self.performances)

    @property
    def break_even_price(self):
        return self.cost_per_share / (
            1 - self.security.STOCK_SALE_DEFAULT_COMMISSION_RATE
        )

    @property
    def held_security_profit(self):
        return sum(
            performance.held_security_profit for performance in self.performances
        )

    @property
    def profit_from_held_securities_percentage(self):
        return (self.held_security_profit / self.cost * 100) if self.cost != 0 else 0

    @property
    def sold_value_minus_commission(self):
        return sum(
            performance.sold_value_minus_commission for performance in self.performances
        )

    @property
    def profit_from_sold_securities(self):
        return sum(
            performance.profit_from_sold_securities for performance in self.performances
        )

    @property
    def sold_value(self):
        return sum(performance.sold_value for performance in self.performances)

    @property
    def total_profit(self):
        return sum(performance.total_profit for performance in self.performances)

    @property
    def average_sold_price(self):
        sold_volume = self.sold_volume
        if sold_volume <= 0:
            return 0
        return self.sold_value / sold_volume

    @property
    def sold_volume_since_start(self) -> int:
        return sum(
            performance.sold_volume_since_start for performance in self.performances
        )

    @property
    def sold_value_since_start(self) -> int:
        return sum(
            performance.sold_value_since_start for performance in self.performances
        )

    @property
    def sold_value_minus_commission_since_start(self) -> int:
        return sum(
            performance.sold_value_minus_commission_since_start
            for performance in self.performances
        )

    @property
    def total_profit_since_start(self) -> int:
        return sum(
            performance.total_profit_since_start for performance in self.performances
        )

    @cached_property
    def profit_from_sold_securities_minus_commission_since_start(self) -> int:
        return sum(
            performance.profit_from_sold_securities_minus_commission_since_start
            for performance in self.performances
        )

    @property
    def average_sold_price_since_start(self) -> int:
        sold_volume_since_start = self.sold_volume_since_start
        if sold_volume_since_start <= 0:
            return 0
        return int(self.sold_value_since_start / sold_volume_since_start)
