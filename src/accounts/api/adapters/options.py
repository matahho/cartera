from django.utils import timezone

from securities.analyzer import SecurityAnalyzer
from securities.models import SecurityChange
from securities.visitors import OptionPerformanceActionVisitor


class PortfolioManagerOptionAdapter:
    def __init__(self, portfolio_manager, option_security, target_datetime):
        self.security = option_security
        self.portfolio_manager = portfolio_manager
        self.target_date = target_datetime or timezone.now()
        self.analyzers = self._generate_analyzers(self.target_date)
        self.aggregated_performance = AggregatedOptionAnalyzerAdapter(
            self.analyzers, self.security
        )

    def _generate_analyzers(self, target_datetime):
        security_changes = SecurityChange.objects.filter(
            datetime__lte=target_datetime,
            portfolio__portfolio_manager=self.portfolio_manager,
            security=self.security,
        ).distinct('security', 'portfolio')
        analyzers = [
            SecurityAnalyzer(
                filter_kwargs={'portfolio': item.portfolio},
                security=item.security,
                target_datetime=target_datetime,
                visitor_class=OptionPerformanceActionVisitor,
            )
            for item in security_changes
        ]
        for item in analyzers:
            item.calculate_all()
        return analyzers


class AggregatedOptionAnalyzerAdapter:
    def __init__(self, analyzers, security):
        self.analyzers = analyzers
        self.security = security

    @property
    def cost(self):
        return sum(analyzer.cost for analyzer in self.analyzers)

    @property
    def volume(self):
        return sum(analyzer.volume for analyzer in self.analyzers)

    @property
    def value(self):
        if not self.analyzers:
            return 0
        return sum(analyzer.value for analyzer in self.analyzers)

    @property
    def cost_per_share(self):
        total_cost = sum(analyzer.cost for analyzer in self.analyzers)
        total_volume = sum(analyzer.volume for analyzer in self.analyzers)
        return total_cost / total_volume if total_volume > 0 else 0
