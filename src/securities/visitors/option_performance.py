from securities.visitors import SecurityPerformanceActionVisitor


class OptionPerformanceActionVisitor(SecurityPerformanceActionVisitor):
    def visit_sale(self, sale):
        self.cost -= sale.total_value
        self.volume -= sale.volume
        self.sold_volume += sale.volume
        self.sold_value += sale.total_value

    def visit_security_withdrawal(self, security_withdrawal):
        self.cost -= (
            security_withdrawal.withdrawal_volume * security_withdrawal.withdrawal_price
        )
        self.volume -= security_withdrawal.withdrawal_volume
        self.sold_volume += security_withdrawal.withdrawal_volume
        self.sold_value += (
            security_withdrawal.withdrawal_volume * security_withdrawal.withdrawal_price
        )

    def visit_capital_raise(self, capital_raise):
        pass

    def visit_stock_right_usage(self, stock_right_usage):
        pass
