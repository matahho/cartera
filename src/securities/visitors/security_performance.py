import datetime

from actions.capital_raise.models import CapitalRaise
from actions.portfolio_manager_commissions.models import PortfolioManagerCommission
from actions.visitors.base_visitor import BaseVisitor
from securities.models import Security
from securities.repository import SecurityRepository
from securities.visitors.base import SecurityPerformanceVisitorMixin


class StockPerformanceActionVisitor(SecurityPerformanceVisitorMixin, BaseVisitor):
    def visit_capital_raise(self, capital_raise: CapitalRaise):
        issued_stock_rights_volume = capital_raise.issued_stock_rights
        bonus_shares = capital_raise.issued_bonus_shares
        self.security_performance.total_volume += bonus_shares
        self.security_performance.total_non_tradable_volume += bonus_shares
        self.security_performance.total_volume = int(
            self.security_performance.total_volume
        )
        self.security_performance.total_non_tradable_volume = int(
            self.security_performance.total_non_tradable_volume
        )
        temp_volume = (
            self.security_performance.total_volume + issued_stock_rights_volume
        )
        self.security_performance.cost = (
            (
                self.security_performance.cost
                + (Security.SECURITY_NOMINAL_PRICE * issued_stock_rights_volume)
            )
            / temp_volume
            if temp_volume
            else 0
        ) * self.security_performance.total_volume

    def visit_portfolio_manager_commission(
        self, pm_commission: PortfolioManagerCommission
    ):
        pass

    def visit_financial_cost(self, f_cost):
        pass

    def visit_dps(self, dps):
        self.security_performance.dps += dps.get_total_amount()
        self.security_performance.dps_since_first_action += dps.get_total_amount()

    def visit_investment_yield(self, investment_yield):
        self.security_performance.investment_yield += investment_yield.total_value
        self.security_performance.investment_yield_since_first_action += (
            investment_yield.total_value
        )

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

        stock_right_security = SecurityRepository().get_by_id(
            stock_right_usage.stock_right_security_id
        )
        if 'portfolio' in self.filter_kwargs:
            stock_right_analyzer = PortfolioSecurityAnalyzer(
                security=stock_right_security,
                portfolio=self.filter_kwargs['portfolio'],
                # We want to analyze the security and find it's cost right before applying this action
                target_datetime=stock_right_usage.datetime
                - datetime.timedelta(microseconds=1),
                calculation_context=self.calculation_context,
            )
        else:
            stock_right_analyzer = PortfolioManagerSecurityAnalyzer(
                security=stock_right_security,
                portfolio_manager=self.filter_kwargs['portfolio__portfolio_manager'],
                # We want to analyze the security and find it's cost right before applying this action
                target_datetime=stock_right_usage.datetime
                - datetime.timedelta(microseconds=1),
                calculation_context=self.calculation_context,
            )

        stock_right_analyzer.calculate_all()
        if stock_right_analyzer.security_performance.total_volume:
            cost_per_share = (
                stock_right_analyzer.security_performance.cost
                / stock_right_analyzer.security_performance.total_volume
            )
            self.security_performance.cost += abs(
                stock_right_usage.get_balance_change_amount()
            ) + (cost_per_share * stock_right_usage.used_volume)
        else:
            self.security_performance.cost += abs(
                stock_right_usage.get_balance_change_amount()
            )

        self.security_performance.total_volume += stock_right_usage.used_volume
        self.security_performance.total_non_tradable_volume += (
            stock_right_usage.used_volume
        )
        self.security_performance.total_spent_since_first_action += (
            stock_right_usage.get_balance_change_amount()
        )

    def visit_denied_stock_right_usage(self, denied_stock_right_usage):
        self.security_performance.total_volume += denied_stock_right_usage.used_volume
        self.security_performance.total_non_tradable_volume += (
            denied_stock_right_usage.used_volume
        )

    def visit_stock_right_dismissal(self, dismissal):
        pass

    def visit_capital_raise_registration(self, capital_raise_registration):
        self.security_performance.total_non_tradable_volume -= (
            capital_raise_registration.registered_bonus_shares_count
        )
        self.security_performance.total_tradable_volume += (
            capital_raise_registration.registered_bonus_shares_count
        )

    def visit_option_settlement(self, option_settlement):
        underlying_asset_volume_change = option_settlement.get_underlying_asset_change()
        if underlying_asset_volume_change >= 0:
            self.security_performance.cost += (
                underlying_asset_volume_change * option_settlement.strike_price
            )
            self.security_performance.total_spent_since_first_action += (
                underlying_asset_volume_change * option_settlement.strike_price
            )
        else:
            self.security_performance.cost *= (
                1
                - (
                    underlying_asset_volume_change
                    * -1
                    / self.security_performance.total_volume
                )
                if self.security_performance.total_volume
                else 1
            )
            self.security_performance.sold_volume -= underlying_asset_volume_change
            self.security_performance.sold_value -= (
                underlying_asset_volume_change * option_settlement.strike_price
            )
            self.security_performance.sold_value_since_first_action = (
                underlying_asset_volume_change * option_settlement.strike_price
            )
            self.security_performance.sold_volume_since_first_action = (
                underlying_asset_volume_change
            )
        new_volume = (
            self.security_performance.total_volume + underlying_asset_volume_change
        )
        if new_volume <= 0:
            self.security_performance.cost = 0
        self.security_performance.total_volume = new_volume
        self.security_performance.total_tradable_volume += (
            underlying_asset_volume_change
        )

    def visit_underwrite_conversion(self, underwrite):
        self.security_performance.cost += underwrite.get_converted_value()
        self.security_performance.total_spent_since_first_action += (
            underwrite.get_converted_value()
        )
        self.security_performance.total_volume += underwrite.volume
        self.security_performance.total_tradable_volume += underwrite.volume
