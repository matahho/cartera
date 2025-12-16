from decimal import Decimal

from actions.capital_raise.models import CapitalRaise
from actions.portfolio_manager_commissions.models import PortfolioManagerCommission
from actions.visitors.base_visitor import BaseVisitor
from securities.models import Security


class StockRightPerformanceActionVisitor(BaseVisitor):
    def __init__(self, filter_kwargs):
        self.filter_kwargs = filter_kwargs
        self.cost = 0
        self.volume = 0
        self.sold_volume = 0
        self.sold_value = 0

    def visit_buy(self, buy):
        self.cost += buy.total_value
        self.volume += buy.volume

    def visit_sale(self, sale):
        self.cost *= 1 - (sale.volume / self.volume) if self.volume else 1
        self.volume -= sale.volume
        self.sold_volume += sale.volume
        self.sold_value += sale.total_value

    def visit_deposit(self, deposit):
        pass

    def visit_withdrawal(self, withdrawal):
        pass

    def visit_capital_raise(self, capital_raise: CapitalRaise):
        self.volume += capital_raise.get_dynamic_issued_stocks_right_volume()
        self.volume = int(self.volume)

        from securities.analyzer.concrete_analyzers import (
            PortfolioSecurityAnalyzer,
            PortfolioManagerSecurityAnalyzer,
        )

        if 'portfolio' in self.filter_kwargs:
            analyzer = PortfolioSecurityAnalyzer(
                security=capital_raise.security,
                portfolio=self.filter_kwargs['portfolio'],
                target_datetime=capital_raise.datetime,
            )
        else:
            analyzer = PortfolioManagerSecurityAnalyzer(
                security=capital_raise.security,
                portfolio_manager=self.filter_kwargs['portfolio__portfolio_manager'],
                target_datetime=capital_raise.datetime,
            )

        analyzer.calculate_all()
        if analyzer.cost:
            external_rate = capital_raise.get_external_capital_raise_rate()
            total_rate = Decimal(
                str(capital_raise.get_internal_capital_raise_rate())
            ) + Decimal(str(external_rate))
            stock_right_to_total_rate = external_rate / (1 + total_rate)
            stock_right_cost = (
                analyzer.cost
                * stock_right_to_total_rate
                / (1 - stock_right_to_total_rate)
            )
            self.cost += int(stock_right_cost)
            self.cost -= (
                Security.SECURITY_NOMINAL_PRICE
                * capital_raise.get_dynamic_issued_stocks_right_volume()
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
        self.cost *= (
            1 - (stock_right_usage.used_volume / self.volume) if self.volume else 1
        )
        self.volume -= stock_right_usage.used_volume

    def visit_denied_stock_right_usage(self, denied_stock_right_usage):
        self.cost *= (
            1 - (denied_stock_right_usage.used_volume / self.volume)
            if self.volume
            else 1
        )
        self.volume -= denied_stock_right_usage.used_volume

    def visit_stock_right_dismissal(self, dismissal):
        self.cost *= (
            1 - (dismissal.dismissed_volume / self.volume) if self.volume else 1
        )
        self.volume -= dismissal.dismissed_volume

    def visit_security_deposit(self, security_deposit):
        self.cost += security_deposit.total_paid_amount
        self.volume += security_deposit.deposit_volume

    def visit_security_withdrawal(self, security_withdrawal):
        self.cost *= (
            (1 - (security_withdrawal.withdrawal_volume / self.volume))
            if self.volume
            else 1
        )
        self.volume -= security_withdrawal.withdrawal_volume
        self.sold_volume += security_withdrawal.withdrawal_volume
        self.sold_value += (
            security_withdrawal.withdrawal_volume * security_withdrawal.withdrawal_price
        )

    def visit_capital_raise_registration(self, capital_raise_registration):
        pass

    def visit_investment_yield(self, investment_yield):
        pass

    def visit_option_settlement(self, option_settlement):
        pass

    def visit_underwrite_conversion(self, underwrite):
        pass

    def visit_income(self, income):
        pass
