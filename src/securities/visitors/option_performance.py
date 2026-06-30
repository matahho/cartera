from actions.option_settlements.models import OptionSettlement
from actions.visitors.base_visitor import BaseVisitor
from securities.visitors.base import SecurityPerformanceVisitorMixin


class OptionPerformanceActionVisitor(SecurityPerformanceVisitorMixin, BaseVisitor):
    def visit_buy(self, buy):
        self.security_performance.total_spent_since_first_action += buy.total_value
        self.security_performance.bought_volume_since_first_action += buy.volume
        self.security_performance.bought_value_since_first_action += buy.total_value

        if self.security_performance.total_volume >= 0:
            self.security_performance.cost += buy.total_value
            self.security_performance.total_volume += buy.volume
            self.security_performance.total_tradable_volume += buy.volume
        else:
            new_volume = self.security_performance.total_volume + buy.volume
            if new_volume >= 0:
                self.security_performance.cost = (
                    new_volume / buy.volume * buy.total_value
                )
                self.security_performance.sold_volume = 0
                self.security_performance.sold_value = 0
            else:
                self.security_performance.cost *= 1 - (
                    buy.volume / abs(self.security_performance.total_volume)
                )

            self.security_performance.total_volume = new_volume
            self.security_performance.total_tradable_volume += buy.volume

    def visit_sale(self, sale):
        self.security_performance.sold_volume_since_first_action += sale.volume
        self.security_performance.sold_value_since_first_action += sale.total_value
        if self.security_performance.total_volume > 0:
            new_volume = self.security_performance.total_volume - sale.volume
            if new_volume <= 0:
                self.security_performance.cost = (
                    new_volume / sale.volume * sale.total_value
                )
                self.security_performance.sold_volume = abs(new_volume)
                self.security_performance.sold_value = abs(
                    self.security_performance.cost
                )
            else:
                self.security_performance.cost *= 1 - (
                    sale.volume / self.security_performance.total_volume
                )
                self.security_performance.sold_volume += sale.volume
                self.security_performance.sold_value += sale.total_value
            self.security_performance.total_volume = new_volume
            self.security_performance.total_tradable_volume -= sale.volume

        else:
            self.security_performance.cost -= sale.total_value
            self.security_performance.total_volume -= sale.volume
            self.security_performance.total_tradable_volume -= sale.volume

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
        self.security_performance.total_spent_since_first_action += (
            security_deposit.total_paid_amount
        )
        if self.security_performance.total_volume >= 0:
            self.security_performance.cost += security_deposit.total_paid_amount
            self.security_performance.total_volume += security_deposit.deposit_volume
            self.security_performance.total_tradable_volume += (
                security_deposit.deposit_volume
            )
        else:
            new_volume = (
                self.security_performance.total_volume + security_deposit.deposit_volume
            )
            if new_volume >= 0:
                self.security_performance.cost = (
                    new_volume
                    / security_deposit.deposit_volume
                    * security_deposit.total_paid_amount
                )
                self.security_performance.sold_volume = 0
                self.security_performance.sold_value = 0
            else:
                self.security_performance.cost *= 1 - (
                    security_deposit.deposit_volume
                    / self.security_performance.total_volume
                )

            self.security_performance.total_volume = new_volume
            self.security_performance.total_tradable_volume += (
                security_deposit.deposit_volume
            )

    def visit_security_withdrawal(self, security_withdrawal):
        self.security_performance.sold_value_since_first_action += (
            security_withdrawal.withdrawal_volume * security_withdrawal.withdrawal_price
        )
        self.security_performance.sold_volume_since_first_action += (
            security_withdrawal.withdrawal_volume
        )
        if self.security_performance.total_volume > 0:
            new_volume = (
                self.security_performance.total_volume
                - security_withdrawal.withdrawal_volume
            )
            if new_volume <= 0:
                self.security_performance.cost = (
                    new_volume
                    / security_withdrawal.withdrawal_volume
                    * security_withdrawal.withdrawal_price
                    * security_withdrawal.withdrawal_volume
                )
                self.security_performance.sold_volume = abs(new_volume)
                self.security_performance.sold_value = abs(
                    self.security_performance.cost
                )
            else:
                self.security_performance.cost *= 1 - (
                    security_withdrawal.withdrawal_volume
                    / self.security_performance.total_volume
                )
                self.security_performance.sold_volume += (
                    security_withdrawal.withdrawal_volume
                )
                self.security_performance.sold_value += (
                    security_withdrawal.withdrawal_price
                    * security_withdrawal.withdrawal_volume
                )
            self.security_performance.total_volume = new_volume
            self.security_performance.total_tradable_volume -= (
                security_withdrawal.withdrawal_volume
            )
        else:
            self.security_performance.cost -= (
                security_withdrawal.withdrawal_price
                * security_withdrawal.withdrawal_volume
            )
            self.security_performance.total_volume -= (
                security_withdrawal.withdrawal_volume
            )
            self.security_performance.total_tradable_volume -= (
                security_withdrawal.withdrawal_volume
            )

    def visit_capital_raise_registration(self, capital_raise_registration):
        pass

    def visit_investment_yield(self, investment_yield):
        pass

    def visit_option_settlement(self, option_settlement: OptionSettlement):
        self.security_performance.cost *= (
            1
            - (
                option_settlement.get_option_volume_change()
                * -1
                / self.security_performance.total_volume
            )
            if self.security_performance.total_volume
            else 1
        )
        self.security_performance.total_volume += (
            option_settlement.get_option_volume_change()
        )
        self.security_performance.total_tradable_volume += (
            option_settlement.get_option_volume_change()
        )
        if self.security_performance.total_volume <= 0:
            self.security_performance.reset_last_open_position_values()
