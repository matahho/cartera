class SecurityPerformanceActionVisitor:
    def __init__(self):
        self.cost = 0
        self.volume = 0
        self.sold_volume = 0
        self.sold_value = 0

    def visit_buy(self, buy):
        self.cost += buy.price * buy.volume
        self.volume += buy.volume

    def visit_sale(self, sale):
        self.cost *= 1 - (sale.volume / self.volume) if self.volume else 1
        self.volume -= sale.volume
        self.sold_volume += sale.volume
        self.sold_value += sale.volume * sale.price

    def visit_capital_raise(self, capital_raise):
        self.volume += capital_raise.get_issued_bonus_share_volume()
