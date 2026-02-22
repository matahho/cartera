import datetime

from actions.capital_raise.models import CapitalRaise
from actions.portfolio_manager_commissions.models import PortfolioManagerCommission
from actions.visitors.base_visitor import BaseVisitor
from securities.models import Security
from securities.visitors.base import SecurityPerformanceVisitorMixin


class StockPerformanceActionVisitor(SecurityPerformanceVisitorMixin, BaseVisitor):
    def visit_capital_raise(self, capital_raise: CapitalRaise):
        internal_rate = capital_raise.get_internal_capital_raise_rate()
        issued_stock_rights_volume = capital_raise.get_issued_stock_right_volume()
        self.volume *= 1 + internal_rate
        self.volume = int(self.volume)
        temp_volume = self.volume + issued_stock_rights_volume
        self.cost = (
            (self.cost + (Security.SECURITY_NOMINAL_PRICE * issued_stock_rights_volume))
            / temp_volume
            if temp_volume
            else 0
        ) * self.volume

    def visit_portfolio_manager_commission(
        self, pm_commission: PortfolioManagerCommission
    ):
        pass

    def visit_financial_cost(self, f_cost):
        pass

    def visit_dps(self, dps):
        self.dps += dps.get_total_amount()

    def visit_investment_yield(self, investment_yield):
        self.investment_yield += investment_yield.total_value

    def visit_receivable_transfer(self, receivable_transfer):
        pass

    def visit_checkout_and_withdrawal(self, c_and_withdraw):
        pass

    def visit_checkout_and_deposit(self, c_and_deposit):
        pass

    def visit_stock_right_usage(self, stock_right_usage):
        from securities.analyzer.concrete_analyzers import (
            PortfolioSecurityAnalyzer,
            PortfolioManagerSecurityAnalyzer,
        )

        if 'portfolio' in self.filter_kwargs:
            stock_right_analyzer = PortfolioSecurityAnalyzer(
                security=stock_right_usage.stock_right_security,
                portfolio=self.filter_kwargs['portfolio'],
                # We want to analyze the security and find it's cost right before applying this action
                target_datetime=stock_right_usage.datetime
                - datetime.timedelta(microseconds=1),
            )
        else:
            stock_right_analyzer = PortfolioManagerSecurityAnalyzer(
                security=stock_right_usage.stock_right_security,
                portfolio_manager=self.filter_kwargs['portfolio__portfolio_manager'],
                # We want to analyze the security and find it's cost right before applying this action
                target_datetime=stock_right_usage.datetime
                - datetime.timedelta(microseconds=1),
            )

        stock_right_analyzer.calculate_all()
        if stock_right_analyzer.volume:
            cost_per_share = stock_right_analyzer.cost / stock_right_analyzer.volume
            self.cost += abs(stock_right_usage.get_balance_change_amount()) + (
                cost_per_share * stock_right_usage.used_volume
            )
        else:
            self.cost += abs(stock_right_usage.get_balance_change_amount())

        self.volume += stock_right_usage.used_volume
        self.total_spent_since_first_action += (
            stock_right_usage.get_balance_change_amount()
        )

    def visit_denied_stock_right_usage(self, denied_stock_right_usage):
        self.volume += denied_stock_right_usage.used_volume

    def visit_stock_right_dismissal(self, dismissal):
        pass

    def visit_capital_raise_registration(self, capital_raise_registration):
        pass

    def visit_option_settlement(self, option_settlement):
        underlying_asset_volume_change = option_settlement.get_underlying_asset_change()
        if underlying_asset_volume_change >= 0:
            self.cost += underlying_asset_volume_change * option_settlement.strike_price
            self.total_spent_since_first_action += (
                underlying_asset_volume_change * option_settlement.strike_price
            )
        else:
            self.cost *= (
                1 - (underlying_asset_volume_change * -1 / self.volume)
                if self.volume
                else 1
            )
            self.sold_volume -= underlying_asset_volume_change
            self.sold_value -= (
                underlying_asset_volume_change * option_settlement.strike_price
            )
            self.sold_value_since_first_action = (
                underlying_asset_volume_change * option_settlement.strike_price
            )
            self.sold_volume_since_first_action = underlying_asset_volume_change
        new_volume = self.volume + underlying_asset_volume_change
        if new_volume <= 0:
            self.cost = 0
        self.volume = new_volume

    def visit_underwrite_conversion(self, underwrite):
        self.cost += underwrite.get_converted_value()
        self.total_spent_since_first_action += underwrite.get_converted_value()
        self.volume += underwrite.volume
