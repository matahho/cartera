from functools import cache

from portfolios.nav_calculator.base import BaseNAVCalculator
from securities.analyzer.concrete_analyzers import (
    PortfolioSecurityAnalyzer,
    PortfolioManagerSecurityAnalyzer,
)


class PortfolioNAVCalculator(BaseNAVCalculator):
    def __init__(self, portfolio, *args, **kwargs):
        self.portfolio = portfolio
        super().__init__(*args, **kwargs)

    def _create_filter_of_changes(self):
        return {'portfolio': self.portfolio}

    @cache
    def _get_value_of_derivatives_for_a_datetime(self, datetime):
        total_value = 0
        owned_derivatives = self._get_owned_securities_for_a_datetime(
            datetime, self._derivatives_security_changes
        ).values()
        for owned_derivative in owned_derivatives:
            analyzer = PortfolioSecurityAnalyzer(
                security=owned_derivative.security,
                target_datetime=datetime,
                portfolio=self.portfolio,
                security_changes=self._derivatives_security_changes,
                base_actions_qs=self._derivative_actions,
            )
            analyzer.calculate_all()
            total_value += analyzer.cost
        return total_value


class PortfolioManagerNAVCalculator(BaseNAVCalculator):
    def __init__(self, portfolio_manager, *args, **kwargs):
        self.portfolio_manager = portfolio_manager
        super().__init__(*args, **kwargs)

    def _create_filter_of_changes(self):
        return {'portfolio__portfolio_manager': self.portfolio_manager}

    @cache
    def _get_value_of_derivatives_for_a_datetime(self, datetime):
        total_value = 0
        owned_derivatives = self._get_owned_securities_for_a_datetime(
            datetime, self._derivatives_security_changes
        ).values()
        for owned_derivative in owned_derivatives:
            analyzer = PortfolioManagerSecurityAnalyzer(
                security=owned_derivative.security,
                target_datetime=datetime,
                portfolio_manager=self.portfolio_manager,
                security_changes=self._derivatives_security_changes,
                base_actions_qs=self._derivative_actions,
            )
            analyzer.calculate_all()
            total_value += analyzer.cost
        return total_value
