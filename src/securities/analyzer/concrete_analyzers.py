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


class PortfolioManagerSecurityAnalyzer(BaseSecurityAnalyzer):
    def __init__(self, portfolio_manager, *args, **kwargs):
        self.portfolio_manager = portfolio_manager
        super().__init__(*args, **kwargs)

    def _create_filter_kwargs(self):
        return {'portfolio__portfolio_manager': self.portfolio_manager}
