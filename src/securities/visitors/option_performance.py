from actions.cost_amendments.models import CostAmendment
from actions.option_settlements.models import OptionSettlement
from actions.underwrites.models import UnderwriteConversion
from actions.visitors.base_visitor import BaseVisitor
from securities.visitors.base import SecurityPerformanceVisitorMixin


class OptionPerformanceActionVisitor(SecurityPerformanceVisitorMixin, BaseVisitor):
    def visit_buy(self, buy):
        self.total_spent_since_first_action += buy.total_value

        if self.volume >= 0:
            self.cost += buy.total_value
            self.volume += buy.volume
        else:
            new_volume = self.volume + buy.volume
            if new_volume >= 0:
                self.cost = new_volume / buy.volume * buy.total_value
                self.sold_volume = 0
                self.sold_value = 0
            else:
                self.cost *= 1 - (buy.volume / self.volume)

            self.volume = new_volume

    def visit_sale(self, sale):
        self.sold_volume_since_first_action += sale.volume
        self.sold_value_since_first_action += sale.total_value
        if self.volume > 0:
            new_volume = self.volume - sale.volume
            if new_volume <= 0:
                self.cost = new_volume / sale.volume * sale.total_value
                self.sold_volume = abs(new_volume)
                self.sold_value = abs(self.cost)
            else:
                self.cost *= 1 - (sale.volume / self.volume)
                self.sold_volume += sale.volume
                self.sold_value += sale.total_value
            self.volume = new_volume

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
        self.total_spent_since_first_action += security_deposit.total_paid_amount
        if self.volume >= 0:
            self.cost += security_deposit.total_paid_amount
            self.volume += security_deposit.deposit_volume
        else:
            new_volume = self.volume + security_deposit.deposit_volume
            if new_volume >= 0:
                self.cost = (
                    new_volume
                    / security_deposit.volume
                    * security_deposit.total_paid_amount
                )
                self.sold_volume = 0
                self.sold_value = 0
            else:
                self.cost *= 1 - (security_deposit.deposit_volume / self.volume)

            self.volume = new_volume

    def visit_security_withdrawal(self, security_withdrawal):
        self.sold_value_since_first_action += (
            security_withdrawal.withdrawal_volume * security_withdrawal.withdrawal_price
        )
        self.sold_volume_since_first_action += security_withdrawal.withdrawal_volume
        if self.volume > 0:
            new_volume = self.volume - security_withdrawal.withdrawal_volume
            if new_volume <= 0:
                self.cost = (
                    new_volume
                    / security_withdrawal.withdrawal_volume
                    * security_withdrawal.withdrawal_price
                    * security_withdrawal.withdrawal_volume
                )
                self.sold_volume = abs(new_volume)
                self.sold_value = abs(self.cost)
            else:
                self.cost *= 1 - (security_withdrawal.withdrawal_volume / self.volume)
                self.sold_volume += security_withdrawal.withdrawal_volume
                self.sold_value += (
                    security_withdrawal.withdrawal_price
                    * security_withdrawal.withdrawal_volume
                )
            self.volume = new_volume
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
        if self.volume <= 0:
            self.cost = 0
            self.sold_value = 0
            self.sold_volume = 0

    def visit_underwrite_conversion(self, underwrite: UnderwriteConversion):
        pass

    def visit_income(self, income):
        pass

    def visit_cost_amendment(self, cost_amendment: CostAmendment):
        self.cost += cost_amendment.change_amount
        self.total_spent_since_first_action += cost_amendment.change_amount
