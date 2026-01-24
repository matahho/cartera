from functools import cache

from portfolios.models.preferences import PortfolioPreferencesLog
from portfolios.nav_calculator.base import BaseNAVCalculator
from securities.analyzer.concrete_analyzers import (
    PortfolioSecurityAnalyzer,
    PortfolioManagerSecurityAnalyzer,
)
from securities.analyzer.repository.mongo import (
    PortfolioSecurityAnalyzerMongoRepository,
)
from securities.utils import get_security_sales_dict_of_a_portfolio


class PortfolioNAVCalculator(BaseNAVCalculator):
    def __init__(self, portfolio, *args, **kwargs):
        self.portfolio = portfolio
        self.portfolio_preferences_logs = list(
            PortfolioPreferencesLog.objects.filter(portfolio=self.portfolio).order_by(
                '-created'
            )
        )
        super().__init__(*args, **kwargs)
        repo = PortfolioSecurityAnalyzerMongoRepository()
        self._min_rehydration_datetime = self.portfolio.get_min_rehydration_datetime()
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
            datetime, self._derivatives_security_changes
        ).values()
        sales_dict = self._get_sales_dict([item.security for item in owned_derivatives])
        for owned_derivative in owned_derivatives:
            analyzer = PortfolioSecurityAnalyzer(
                security=owned_derivative.security,
                target_datetime=datetime,
                portfolio=self.portfolio,
                security_changes=self._derivatives_security_changes,
                base_actions_qs=self._derivative_actions,
                snapshot=self._all_portfolio_security_snapshots.get(
                    datetime.date().isoformat(), {}
                ).get(owned_derivative.security.enigma_id),
                snapshots_rehydrated_at=self._min_rehydration_datetime,
                sales=sales_dict.get(owned_derivative.security.id, []),
            )
            analyzer.calculate_all()
            total_value += analyzer.cost
        return total_value

    @cache
    def _get_receivables_total_value_for_a_datetime(self, datetime):
        target_receivables = list(
            filter(lambda x: x.datetime <= datetime, self._receivables)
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

    def _get_sales_dict(self, securities):
        if self.security_sales_dict is None:
            self.security_sales_dict = get_security_sales_dict_of_a_portfolio(
                portfolio=self.portfolio,
                target_datetime=self.target_datetime,
                security_ids=[item.id for item in securities],
            )
        return self.security_sales_dict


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
