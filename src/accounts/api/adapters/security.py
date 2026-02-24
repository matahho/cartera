from functools import cached_property

from django.utils import timezone

from securities.analyzer.concrete_analyzers import PortfolioSecurityAnalyzer
from securities.models import SecurityChange, SecurityWithTradeMarket


class PortfolioManagerSecurityAdapter:
    def __init__(self, portfolio_manager, security, target_datetime=None):
        self.security = security
        self.portfolio_manager = portfolio_manager
        self.target_datetime = target_datetime
        if self.target_datetime is None:
            self.target_datetime = timezone.now()
        self.performances = self._generate_performances(self.target_datetime)
        self.aggregated_performance = AggregatedPerformanceAdapter(
            self.performances, self.security
        )

    def _generate_performances(self, target_datetime):
        security_changes = SecurityChange.objects.filter(
            datetime__lte=target_datetime,
            portfolio__portfolio_manager=self.portfolio_manager,
            security=self.security,
        ).distinct('security', 'portfolio')
        sec_map = (
            SecurityWithTradeMarket.objects.filter(
                id__in=[item.security_id for item in security_changes],
            )
            .select_related('underwrite_detail', 'fund_detail')
            .in_bulk(field_name='id')
        )

        return [
            PortfolioSecurityAnalyzer(
                portfolio=item.portfolio,
                security=sec_map[item.security_id],
                target_datetime=target_datetime,
            ).calculate_all()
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
            performance.total_volume for performance in self.performances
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
    def sold_volume_since_first_action(self) -> int:
        return sum(
            performance.sold_volume_since_first_action
            for performance in self.performances
        )

    @property
    def sold_value_since_first_action(self) -> int:
        return sum(
            performance.sold_value_since_first_action
            for performance in self.performances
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
        sold_volume_since_start = self.sold_volume_since_first_action
        if sold_volume_since_start <= 0:
            return 0
        return int(self.sold_value_since_first_action / sold_volume_since_start)
