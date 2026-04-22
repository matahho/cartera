from functools import cache

from portfolios.models.preferences import PortfolioPreferencesLog
from portfolios.nav_calculator.base import BaseNAVCalculator
from portfolios.portfolio_calculation_context import CalculationContext
from securities.analyzer.concrete_analyzers import (
    PortfolioSecurityAnalyzer,
    PortfolioManagerSecurityAnalyzer,
)
from securities.analyzer.repository.mongo import (
    PortfolioSecurityAnalyzerMongoRepository,
)


class PortfolioNAVCalculator(BaseNAVCalculator):
    def __init__(self, portfolio, *args, **kwargs):
        self.portfolio = portfolio
        self.portfolio_preferences_logs = (
            PortfolioPreferencesLog.get_list_for_a_portfolio(self.portfolio)
        )
        super().__init__(*args, **kwargs)
        if self.calculation_context is None:
            self.calculation_context = CalculationContext(
                portfolio=self.portfolio, target_datetime=self.target_datetime
            )
        repo = PortfolioSecurityAnalyzerMongoRepository()
        self._min_rehydration_datetime = (
            self.calculation_context.min_rehydration_datetime
            or self.portfolio.get_min_rehydration_datetime()
        )
        self._all_portfolio_security_snapshots = repo.get_all_snapshots_of_a_portfolio(
            max_datetime=self.target_datetime,
            min_rehydration_datetime=self._min_rehydration_datetime,
            portfolio=self.portfolio,
        )

    def _create_filter_of_changes(self):
        return {'portfolio': self.portfolio}

    @cache
    def _get_value_of_derivatives_for_a_datetime(self, datetime):
        total_value = 0
        owned_derivatives = self._get_owned_securities_for_a_datetime(
            datetime, self.calculation_context.derivative_security_changes
        ).values()
        for owned_derivative in owned_derivatives:
            analyzer = PortfolioSecurityAnalyzer(
                security=owned_derivative.security,
                target_datetime=datetime,
                portfolio=self.portfolio,
                base_actions_qs=self.calculation_context.derivative_actions,
            )
            analyzer.calculate_all()
            total_value += analyzer.security_performance.cost
        return total_value

    @cache
    def _get_receivables_total_value_for_a_datetime(self, datetime):
        target_receivables = list(
            filter(
                lambda x: x.datetime <= datetime, self.calculation_context.receivables
            )
        )
        portfolio_preferences = next(
            filter(lambda x: x.created <= datetime, self.portfolio_preferences_logs),
            PortfolioPreferencesLog.get_default_in_memory(),
        )
        return sum(
            receivable.get_discounted_value(
                datetime.date(), portfolio_preferences=portfolio_preferences
            )
            for receivable in target_receivables
        )


class PortfolioManagerNAVCalculator(BaseNAVCalculator):
    def __init__(self, portfolio_manager, *args, **kwargs):
        self.portfolio_manager = portfolio_manager
        super().__init__(*args, **kwargs)
        if self.calculation_context is None:
            self.calculation_context = CalculationContext(
                portfolio_manager=self.portfolio_manager,
                target_datetime=self.target_datetime,
            )

    def _create_filter_of_changes(self):
        return {'portfolio__portfolio_manager': self.portfolio_manager}

    @cache
    def _get_value_of_derivatives_for_a_datetime(self, datetime):
        total_value = 0
        owned_derivatives = self._get_owned_securities_for_a_datetime(
            datetime, self.calculation_context.derivative_security_changes
        ).values()
        for owned_derivative in owned_derivatives:
            analyzer = PortfolioManagerSecurityAnalyzer(
                security=owned_derivative.security,
                target_datetime=datetime,
                portfolio_manager=self.portfolio_manager,
                base_actions_qs=self.calculation_context.derivative_actions,
            )
            analyzer.calculate_all()
            total_value += analyzer.security_performance.cost
        return total_value
