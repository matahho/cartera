from securities.security_performance import SecurityPerformance


class SecurityPerformanceVisitorMixin:
    def __init__(
        self,
        filter_kwargs,
        security_performance: SecurityPerformance,
        calculation_context=None,
    ):
        self.filter_kwargs = filter_kwargs
        self.security_performance = security_performance
        self.calculation_context = calculation_context

    def visit_deposit(self, deposit):
        pass

    def visit_withdrawal(self, withdrawal):
        pass

    def visit_buy(self, buy):
        self.security_performance.cost += buy.total_value
        self.security_performance.total_spent_since_first_action += buy.total_value
        self.security_performance.total_volume += buy.volume
        self.security_performance.total_tradable_volume += buy.volume
        self.security_performance.bought_volume_since_first_action += buy.volume
        self.security_performance.bought_value_since_first_action += buy.total_value

    def visit_sale(self, sale):
        new_volume = self.security_performance.total_volume - sale.volume
        self.security_performance.sold_cost_since_first_action += (
            (
                self.security_performance.cost
                * sale.volume
                / self.security_performance.total_volume
            )
            if self.security_performance.total_volume
            else 0
        )
        if new_volume <= 0:
            self.security_performance.reset_last_open_position_values()
        else:
            self.security_performance.sold_cost += (
                self.security_performance.cost
                * sale.volume
                / self.security_performance.total_volume
                if self.security_performance.total_volume
                else 0
            )
            self.security_performance.cost *= (
                1 - (sale.volume / self.security_performance.total_volume)
                if self.security_performance.total_volume
                else 1
            )
            self.security_performance.sold_volume += sale.volume
            self.security_performance.sold_value += sale.total_value
        self.security_performance.total_volume = new_volume
        self.security_performance.total_tradable_volume -= sale.volume
        self.security_performance.sold_value_since_first_action += sale.total_value
        self.security_performance.sold_volume_since_first_action += sale.volume

    def visit_security_deposit(self, security_deposit):
        self.security_performance.cost += security_deposit.total_paid_amount
        self.security_performance.total_spent_since_first_action += (
            security_deposit.total_paid_amount
        )
        self.security_performance.total_volume += security_deposit.deposit_volume
        if security_deposit.is_tradable:
            self.security_performance.total_tradable_volume += (
                security_deposit.deposit_volume
            )
        else:
            self.security_performance.total_non_tradable_volume += (
                security_deposit.deposit_volume
            )

    def visit_security_withdrawal(self, security_withdrawal):
        new_volume = (
            self.security_performance.total_volume
            - security_withdrawal.withdrawal_volume
        )
        withdrawal_value = (
            security_withdrawal.withdrawal_volume * security_withdrawal.withdrawal_price
        )
        self.security_performance.sold_cost_since_first_action += (
            (
                withdrawal_value
                * security_withdrawal.withdrawal_volume
                / self.security_performance.total_volume
            )
            if self.security_performance.total_volume
            else 0
        )
        if new_volume > 0:
            self.security_performance.sold_cost += (
                (
                    withdrawal_value
                    * security_withdrawal.withdrawal_volume
                    / self.security_performance.total_volume
                )
                if self.security_performance.total_volume
                else 0
            )
            self.security_performance.cost *= (
                (
                    1
                    - (
                        security_withdrawal.withdrawal_volume
                        / self.security_performance.total_volume
                    )
                )
                if self.security_performance.total_volume
                else 1
            )
            self.security_performance.sold_volume += (
                security_withdrawal.withdrawal_volume
            )
            self.security_performance.sold_value += withdrawal_value
        else:
            self.security_performance.cost = 0
            self.security_performance.sold_volume = 0
            self.security_performance.sold_value = 0
            self.security_performance.sold_cost = 0
        self.security_performance.total_volume = new_volume
        self.security_performance.sold_value_since_first_action += withdrawal_value
        self.security_performance.sold_volume_since_first_action += (
            security_withdrawal.withdrawal_volume
        )

    def visit_underwrite_conversion(self, underwrite):
        pass

    def visit_income(self, income):
        pass

    def visit_cost_amendment(self, cost_amendment):
        self.security_performance.cost += cost_amendment.change_amount
        self.security_performance.total_spent_since_first_action += (
            cost_amendment.change_amount
        )
