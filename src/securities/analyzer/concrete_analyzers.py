from securities.analyzer.base import BaseSecurityAnalyzer
from securities.analyzer.repository.mongo import (
    PortfolioSecurityAnalyzerMongoRepository,
)


class PortfolioSecurityAnalyzer(BaseSecurityAnalyzer):
    repository_class = PortfolioSecurityAnalyzerMongoRepository

    def __init__(self, portfolio, *args, **kwargs):
        self.portfolio = portfolio
        super().__init__(*args, **kwargs)

    def _create_filter_kwargs(self):
        return {'portfolio': self.portfolio}

    def _get_rehydration_from_analyze_source(self):
        return self.portfolio.get_min_rehydration_datetime()

    def _get_empty_snapshot(self):
        analyzer = PortfolioSecurityAnalyzer(
            security=self.security,
            portfolio=None,
            target_datetime=None,
            security_changes=None,
            base_actions_qs=None,
        )
        analyzer.sold_volume = 0
        analyzer.sold_value = 0
        analyzer.cost = 0
        analyzer.sold_value_since_start = 0
        analyzer.sold_volume_since_start = 0
        analyzer.volume = 0
        analyzer.last_opened_position_datetime = None
        return analyzer


class PortfolioManagerSecurityAnalyzer(BaseSecurityAnalyzer):
    def __init__(self, portfolio_manager, *args, **kwargs):
        self.portfolio_manager = portfolio_manager
        super().__init__(*args, **kwargs)

    def _create_filter_kwargs(self):
        return {'portfolio__portfolio_manager': self.portfolio_manager}

    def _get_empty_snapshot(self):
        analyzer = PortfolioManagerSecurityAnalyzer(
            security=self.security,
            portfolio_manager=None,
            target_datetime=None,
            security_changes=None,
            base_actions_qs=None,
        )
        analyzer.sold_volume = 0
        analyzer.sold_value = 0
        analyzer.cost = 0
        analyzer.sold_value_since_start = 0
        analyzer.sold_volume_since_start = 0
        analyzer.volume = 0
        analyzer.last_opened_position_datetime = None
        return analyzer

    def _get_rehydration_from_analyze_source(self):
        return None
