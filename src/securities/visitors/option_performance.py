from actions.option_settlements.models import OptionSettlement
from actions.underwrites.models import UnderwriteConversion
from actions.visitors.base_visitor import BaseVisitor


class OptionPerformanceActionVisitor(BaseVisitor):
    def __init__(self):
        self.cost = 0
        self.volume = 0
        self.sold_volume = 0
        self.sold_value = 0

    def visit_buy(self, buy):
        if self.volume >= 0:
            self.cost += buy.total_value
            self.volume += buy.volume
        else:
            self.cost *= 1 - (buy.volume / self.volume)
            self.volume += buy.volume
            self.sold_value += buy.total_value
            self.sold_volume += buy.volume

    def visit_sale(self, sale):
        if self.volume > 0:
            self.cost *= 1 - (sale.volume / self.volume)
            self.volume -= sale.volume
            self.sold_volume += sale.volume
            self.sold_value += sale.total_value
        else:
            self.cost -= sale.total_value
            self.volume -= sale.volume

    def visit_deposit(self, deposit):
        pass

    def visit_withdrawal(self, withdrawal):
        pass

    def visit_capital_raise(self, capital_raise):
        pass

    def visit_portfolio_manager_commission(self, pm_commission):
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

    def visit_stock_right_usage(self, usage):
        pass

    def visit_denied_stock_right_usage(self, denied):
        pass

    def visit_stock_right_dismissal(self, dismissal):
        pass

    def visit_security_deposit(self, security_deposit):
        if self.volume >= 0:
            self.cost += security_deposit.total_paid_amount
            self.volume += security_deposit.deposit_volume
        else:
            self.cost *= 1 - (security_deposit.deposit_volume / self.volume)
            self.volume += security_deposit.deposit_volume
            self.sold_value += security_deposit.total_paid_amount
            self.sold_volume += security_deposit.deposit_volume

    def visit_security_withdrawal(self, security_withdrawal):
        if self.volume > 0:
            self.cost *= 1 - (security_withdrawal.withdrawal_volume / self.volume)
            self.volume -= security_withdrawal.withdrawal_volume
            self.sold_volume += security_withdrawal.withdrawal_volume
            self.sold_value += (
                security_withdrawal.withdrawal_price
                * security_withdrawal.withdrawal_volume
            )
        else:
            self.cost -= (
                security_withdrawal.withdrawal_price
                * security_withdrawal.withdrawal_volume
            )
            self.volume -= security_withdrawal.withdrawal_volume

    def visit_capital_raise_registration(self, capital_raise_registration):
        pass

    def visit_investment_yield(self, investment_yield):
        pass

    def visit_option_settlement(self, option_settlement: OptionSettlement):
        self.cost *= (
            1 - (option_settlement.get_option_volume_change() * -1 / self.volume)
            if self.volume
            else 1
        )
        self.volume += option_settlement.get_option_volume_change()

    def visit_underwrite_conversion(self, underwrite: UnderwriteConversion):
        pass

    def visit_income(self, income):
        pass
