class SecurityPerformanceVisitorMixin:
    def __init__(self, filter_kwargs):
        self.filter_kwargs = filter_kwargs
        self.cost = 0
        self.volume = 0
        self.sold_volume = 0
        self.sold_value = 0
        self.sold_cost = 0
        self.sale_pnl = 0

        self.sold_value_since_first_action = 0
        self.sold_volume_since_first_action = 0
        self.sold_cost_since_first_action = 0
        self.sale_pnl_since_first_action = 0

        self.bought_volume_since_first_action = 0
        self.bought_value_since_first_action = 0

        self.total_spent_since_first_action = 0

        self.dps = 0
        self.investment_yield = 0

    def visit_deposit(self, deposit):
        pass

    def visit_withdrawal(self, withdrawal):
        pass

    def visit_buy(self, buy):
        self.cost += buy.total_value
        self.total_spent_since_first_action += buy.total_value
        self.volume += buy.volume
        self.bought_volume_since_first_action += buy.volume
        self.bought_value_since_first_action += buy.total_value

    def visit_sale(self, sale):
        new_volume = self.volume - sale.volume
        self.sale_pnl_since_first_action += (
            (sale.total_value - (self.cost * sale.volume / self.volume))
            if self.volume
            else 0
        )
        self.sold_cost_since_first_action += (
            (self.cost * sale.volume / self.volume) if self.volume else 0
        )
        if new_volume <= 0:
            self.cost = 0
            self.sold_volume = 0
            self.sold_value = 0
            self.sold_cost = 0
            self.sale_pnl = 0
        else:
            self.sale_pnl += (
                (sale.total_value - (self.cost * sale.volume / self.volume))
                if self.volume
                else 0
            )
            self.sold_cost += (
                self.cost * sale.volume / self.volume if self.volume else 0
            )
            self.cost *= 1 - (sale.volume / self.volume) if self.volume else 1
            self.sold_volume += sale.volume
            self.sold_value += sale.total_value
        self.volume = new_volume
        self.sold_value_since_first_action += sale.total_value
        self.sold_volume_since_first_action += sale.volume

    def visit_security_deposit(self, security_deposit):
        self.cost += security_deposit.total_paid_amount
        self.total_spent_since_first_action += security_deposit.total_paid_amount
        self.volume += security_deposit.deposit_volume

    def visit_security_withdrawal(self, security_withdrawal):
        new_volume = self.volume - security_withdrawal.withdrawal_volume
        withdrawal_value = (
            security_withdrawal.withdrawal_volume * security_withdrawal.withdrawal_price
        )
        self.sale_pnl_since_first_action += (
            (
                withdrawal_value
                - (self.cost * security_withdrawal.withdrawal_volume / self.volume)
            )
            if self.volume
            else 0
        )
        self.sold_cost_since_first_action += (
            (withdrawal_value * security_withdrawal.withdrawal_volume / self.volume)
            if self.volume
            else 0
        )
        if new_volume > 0:
            self.sale_pnl += (
                (
                    withdrawal_value
                    - (self.cost * security_withdrawal.withdrawal_volume / self.volume)
                )
                if self.volume
                else 0
            )
            self.sold_cost += (
                (withdrawal_value * security_withdrawal.withdrawal_volume / self.volume)
                if self.volume
                else 0
            )
            self.cost *= (
                (1 - (security_withdrawal.withdrawal_volume / self.volume))
                if self.volume
                else 1
            )
            self.sold_volume += security_withdrawal.withdrawal_volume
            self.sold_value += withdrawal_value
        else:
            self.cost = 0
            self.sold_volume = 0
            self.sold_value = 0
            self.sold_cost = 0
            self.sale_pnl = 0
        self.volume = new_volume
        self.sold_value_since_first_action += withdrawal_value
        self.sold_volume_since_first_action += security_withdrawal.withdrawal_volume

    def visit_underwrite_conversion(self, underwrite):
        pass

    def visit_income(self, income):
        pass

    def visit_cost_amendment(self, cost_amendment):
        self.cost += cost_amendment.change_amount
        self.total_spent_since_first_action += cost_amendment.change_amount
