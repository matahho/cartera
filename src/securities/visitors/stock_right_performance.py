import datetime

from actions.capital_raise.models import CapitalRaise
from actions.portfolio_manager_commissions.models import PortfolioManagerCommission
from actions.visitors.base_visitor import BaseVisitor
from securities.repository import SecurityRepository
from securities.visitors.base import SecurityPerformanceVisitorMixin


class StockRightPerformanceActionVisitor(SecurityPerformanceVisitorMixin, BaseVisitor):
    def visit_capital_raise(self, capital_raise: CapitalRaise):
        self.security_performance.total_volume += capital_raise.issued_stock_rights
        self.security_performance.total_tradable_volume += (
            capital_raise.issued_stock_rights
        )
        self.security_performance.total_volume = int(
            self.security_performance.total_volume
        )
        self.security_performance.total_tradable_volume = int(
            self.security_performance.total_tradable_volume
        )

        from securities.analyzer.concrete_analyzers import (
            PortfolioSecurityAnalyzer,
            PortfolioManagerSecurityAnalyzer,
        )

        original_security = SecurityRepository().get_by_id(capital_raise.security_id)
        if 'portfolio' in self.filter_kwargs:

            analyzer_before = PortfolioSecurityAnalyzer(
                security=original_security,
                portfolio=self.filter_kwargs['portfolio'],
                target_datetime=capital_raise.datetime
                - datetime.timedelta(microseconds=1),
                calculation_context=self.calculation_context,
            )
            analyzer_after = PortfolioSecurityAnalyzer(
                security=original_security,
                portfolio=self.filter_kwargs['portfolio'],
                target_datetime=capital_raise.datetime,
                calculation_context=self.calculation_context,
            )
        else:
            analyzer_after = PortfolioManagerSecurityAnalyzer(
                security=original_security,
                portfolio_manager=self.filter_kwargs['portfolio__portfolio_manager'],
                target_datetime=capital_raise.datetime,
                calculation_context=self.calculation_context,
            )
            analyzer_before = PortfolioManagerSecurityAnalyzer(
                security=original_security,
                portfolio_manager=self.filter_kwargs['portfolio__portfolio_manager'],
                target_datetime=capital_raise.datetime
                - datetime.timedelta(microseconds=1),
                calculation_context=self.calculation_context,
            )

        analyzer_after.calculate_all()
        analyzer_before.calculate_all()
        if (
            analyzer_after.security_performance.cost
            and analyzer_before.security_performance.cost
        ):
            self.security_performance.cost += (
                analyzer_before.security_performance.cost
                - analyzer_after.security_performance.cost
            )
            self.security_performance.total_spent_since_first_action += (
                analyzer_after.security_performance.cost
            )

    def visit_portfolio_manager_commission(
        self, pm_commission: PortfolioManagerCommission
    ):
        pass

    def visit_financial_cost(self, f_cost):
        pass

    def visit_dps(self, dps):
        pass

    def visit_receivable_transfer(self, receivable_transfer):
        pass

    def visit_checkout_and_withdrawal(self, c_and_withdraw):
        pass

    def visit_checkout_and_deposit(self, c_and_deposit):
        pass

    def visit_stock_right_usage(self, stock_right_usage):
        self.security_performance.cost *= (
            1 - (stock_right_usage.used_volume / self.security_performance.total_volume)
            if self.security_performance.total_volume
            else 1
        )
        self.security_performance.total_volume -= stock_right_usage.used_volume
        self.security_performance.total_tradable_volume -= stock_right_usage.used_volume
        if self.security_performance.total_volume <= 0:
            self.security_performance.reset_last_open_position_values()

    def visit_denied_stock_right_usage(self, denied_stock_right_usage):
        self.security_performance.cost *= (
            1
            - (
                denied_stock_right_usage.used_volume
                / self.security_performance.total_volume
            )
            if self.security_performance.total_volume
            else 1
        )
        self.security_performance.total_volume -= denied_stock_right_usage.used_volume
        self.security_performance.total_tradable_volume -= (
            denied_stock_right_usage.used_volume
        )
        if self.security_performance.total_volume <= 0:
            self.security_performance.reset_last_open_position_values()

    def visit_stock_right_dismissal(self, dismissal):
        self.security_performance.cost *= (
            1 - (dismissal.dismissed_volume / self.security_performance.total_volume)
            if self.security_performance.total_volume
            else 1
        )
        self.security_performance.total_volume -= dismissal.dismissed_volume
        self.security_performance.total_tradable_volume -= dismissal.dismissed_volume
        if self.security_performance.total_volume <= 0:
            self.security_performance.reset_last_open_position_values()

    def visit_capital_raise_registration(self, capital_raise_registration):
        pass

    def visit_investment_yield(self, investment_yield):
        pass

    def visit_option_settlement(self, option_settlement):
        pass
