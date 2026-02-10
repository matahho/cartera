import datetime

from actions.capital_raise.models import CapitalRaise
from actions.portfolio_manager_commissions.models import PortfolioManagerCommission
from actions.visitors.base_visitor import BaseVisitor
from securities.visitors.base import SecurityPerformanceVisitorMixin


class StockRightPerformanceActionVisitor(SecurityPerformanceVisitorMixin, BaseVisitor):
    def visit_capital_raise(self, capital_raise: CapitalRaise):
        self.volume += capital_raise.get_issued_stock_right_volume()
        self.volume = int(self.volume)

        from securities.analyzer.concrete_analyzers import (
            PortfolioSecurityAnalyzer,
            PortfolioManagerSecurityAnalyzer,
        )

        if 'portfolio' in self.filter_kwargs:
            analyzer_before = PortfolioSecurityAnalyzer(
                security=capital_raise.security,
                portfolio=self.filter_kwargs['portfolio'],
                target_datetime=capital_raise.datetime
                - datetime.timedelta(microseconds=1),
            )
            analyzer_after = PortfolioSecurityAnalyzer(
                security=capital_raise.security,
                portfolio=self.filter_kwargs['portfolio'],
                target_datetime=capital_raise.datetime,
            )
        else:
            analyzer_after = PortfolioManagerSecurityAnalyzer(
                security=capital_raise.security,
                portfolio_manager=self.filter_kwargs['portfolio__portfolio_manager'],
                target_datetime=capital_raise.datetime,
            )
            analyzer_before = PortfolioManagerSecurityAnalyzer(
                security=capital_raise.security,
                portfolio_manager=self.filter_kwargs['portfolio__portfolio_manager'],
                target_datetime=capital_raise.datetime
                - datetime.timedelta(microseconds=1),
            )

        analyzer_after.calculate_all()
        analyzer_before.calculate_all()
        if analyzer_after.cost and analyzer_before.cost:
            self.cost += analyzer_before.cost - analyzer_after.cost
            self.total_spent_since_first_action += analyzer_after.cost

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
        self.cost *= (
            1 - (stock_right_usage.used_volume / self.volume) if self.volume else 1
        )
        self.volume -= stock_right_usage.used_volume
        if self.volume <= 0:
            self.cost = 0
            self.sold_volume = 0
            self.sold_value = 0

    def visit_denied_stock_right_usage(self, denied_stock_right_usage):
        self.cost *= (
            1 - (denied_stock_right_usage.used_volume / self.volume)
            if self.volume
            else 1
        )
        self.volume -= denied_stock_right_usage.used_volume
        if self.volume <= 0:
            self.cost = 0
            self.sold_volume = 0
            self.sold_value = 0

    def visit_stock_right_dismissal(self, dismissal):
        self.cost *= (
            1 - (dismissal.dismissed_volume / self.volume) if self.volume else 1
        )
        self.volume -= dismissal.dismissed_volume
        if self.volume <= 0:
            self.cost = 0
            self.sold_volume = 0
            self.sold_value = 0

    def visit_capital_raise_registration(self, capital_raise_registration):
        pass

    def visit_investment_yield(self, investment_yield):
        pass

    def visit_option_settlement(self, option_settlement):
        pass
