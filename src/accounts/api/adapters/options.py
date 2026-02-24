from django.utils import timezone

from securities.analyzer.concrete_analyzers import PortfolioSecurityAnalyzer
from securities.models import SecurityChange


class PortfolioManagerOptionAdapter:
    def __init__(self, portfolio_manager, option_security, target_datetime):
        self.security_with_trade_market = option_security
        self.portfolio_manager = portfolio_manager
        self.target_date = target_datetime or timezone.now()
        self.analyzers = self._generate_analyzers(self.target_date)
        self.aggregated_performance = AggregatedOptionAnalyzerAdapter(
            self.analyzers, self.security_with_trade_market
        )

    def _generate_analyzers(self, target_datetime):
        security_changes = SecurityChange.objects.filter(
            datetime__lte=target_datetime,
            portfolio__portfolio_manager=self.portfolio_manager,
            security=self.security_with_trade_market,
        ).distinct('security', 'portfolio')
        performances = [
            PortfolioSecurityAnalyzer(
                portfolio=item.portfolio,
                security=item.security,
                target_datetime=target_datetime,
            ).calculate_all()
            for item in security_changes
        ]
        return performances


class AggregatedOptionAnalyzerAdapter:
    def __init__(self, performances, security):
        self.performances = performances
        self.security = security

    @property
    def cost(self):
        return sum(performance.cost for performance in self.performances)

    @property
    def total_volume(self):
        return sum(performance.total_volume for performance in self.performances)

    @property
    def value(self):
        if not self.performances:
            return 0
        return sum(performance.value for performance in self.performances)

    @property
    def cost_per_share(self):
        total_cost = sum(performance.cost for performance in self.performances)
        total_volume = sum(
            performance.total_volume for performance in self.performances
        )
        return total_cost / total_volume if total_volume > 0 else 0
