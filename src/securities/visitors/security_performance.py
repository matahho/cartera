class SecurityPerformanceActionVisitor:
    def __init__(self):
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

    def visit_capital_raise(self, capital_raise):
        self.volume += capital_raise.get_issued_bonus_share_volume()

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

    def visit_stock_right_usage(self, stock_right_usage):
        self.volume += stock_right_usage.used_volume
        self.cost += abs(stock_right_usage.get_balance_change_amount())
