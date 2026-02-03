import datetime

from actions.capital_raise.models import CapitalRaise
from actions.cost_amendments.models import CostAmendment
from actions.portfolio_manager_commissions.models import PortfolioManagerCommission
from actions.underwrites.models import UnderwriteConversion
from actions.visitors.base_visitor import BaseVisitor
from securities.models import Security
from securities.visitors.base import SecurityPerformanceVisitorMixin


class StockPerformanceActionVisitor(SecurityPerformanceVisitorMixin, BaseVisitor):
    def visit_buy(self, buy):
        self.cost += buy.total_value
        self.total_spent_since_first_action += buy.total_value
        self.volume += buy.volume

    def visit_sale(self, sale):
        new_volume = self.volume - sale.volume
        if new_volume <= 0:
            self.cost = 0
            self.sold_volume = 0
            self.sold_value = 0
        else:
            self.cost *= 1 - (sale.volume / self.volume) if self.volume else 1
            self.sold_volume += sale.volume
            self.sold_value += sale.total_value

        self.volume = new_volume
        self.sold_value_since_first_action += sale.total_value
        self.sold_volume_since_first_action += sale.volume

    def visit_deposit(self, deposit):
        pass

    def visit_withdrawal(self, withdrawal):
        pass

    def visit_capital_raise(self, capital_raise: CapitalRaise):
        internal_rate = capital_raise.get_internal_capital_raise_rate()
        issued_stock_rights_volume = capital_raise.get_issued_stocks_right_volume()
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
        pass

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

    def visit_security_deposit(self, security_deposit):
        self.cost += security_deposit.total_paid_amount
        self.total_spent_since_first_action += security_deposit.total_paid_amount
        self.volume += security_deposit.deposit_volume

    def visit_security_withdrawal(self, security_withdrawal):
        self.cost *= (
            (1 - (security_withdrawal.withdrawal_volume / self.volume))
            if self.volume
            else 1
        )
        new_volume = self.volume - security_withdrawal.withdrawal_volume
        if new_volume <= 0:
            self.cost = 0
            self.sold_volume = 0
            self.sold_value = 0
        else:
            self.sold_volume += security_withdrawal.withdrawal_volume
            self.sold_value += (
                security_withdrawal.withdrawal_volume
                * security_withdrawal.withdrawal_price
            )
        self.sold_value_since_first_action += (
            security_withdrawal.withdrawal_volume * security_withdrawal.withdrawal_price
        )
        self.sold_volume_since_first_action += security_withdrawal.withdrawal_volume

    def visit_capital_raise_registration(self, capital_raise_registration):
        pass

    def visit_investment_yield(self, investment_yield):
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

    def visit_underwrite_conversion(self, underwrite: UnderwriteConversion):
        self.cost += underwrite.get_converted_value()
        self.total_spent_since_first_action += underwrite.get_converted_value()
        self.volume += underwrite.volume

    def visit_income(self, income):
        pass

    def visit_cost_amendment(self, cost_amendment: CostAmendment):
        self.cost += cost_amendment.change_amount
        self.total_spent_since_first_action += cost_amendment.change_amount
