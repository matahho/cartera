from django.db import models
from django.utils.translation import gettext_lazy as _

from securities import price


class SecurityPerformance(models.Model):
    security_aggregation = models.OneToOneField(
        to='securities.SecurityAggregation',
        verbose_name=_('Security aggregation'),
        related_name='security_performance',
        on_delete=models.CASCADE,
    )
    cost = models.FloatField()
    sold_volume = models.IntegerField()
    sold_value = models.FloatField()

    @property
    def value_minus_commission(self):
        return (
            self.security_aggregation.total_volume
            * self.security_aggregation.security.get_live_price()
            * (1 - self.security_aggregation.security.STOCK_SALE_COMMISSION_RATE)
        )

    @property
    def value(self):
        return (
            self.security_aggregation.total_volume
            * self.security_aggregation.security.get_live_price()
        )

    @property
    def cost_per_share(self):
        return (
            self.cost / self.security_aggregation.total_volume
            if self.security_aggregation.total_volume > 0
            else 0
        )

    @property
    def today_profit(self):
        yesterday_price = price.get_yesterday_price_of_a_security(
            self.security_aggregation.security
        )
        if not yesterday_price:
            return 0
        return (
            self.value - (self.security_aggregation.total_volume * yesterday_price)
        ) * (1 - self.security_aggregation.security.STOCK_SALE_COMMISSION_RATE)

    @property
    def break_even_price(self):
        return self.cost_per_share / (
            1 - self.security_aggregation.security.STOCK_SALE_COMMISSION_RATE
        )

    @property
    def held_security_profit(self):
        return self.value_minus_commission - self.cost

    @property
    def profit_from_held_securities_percentage(self):
        return (self.held_security_profit / self.cost * 100) if self.cost != 0 else 0

    @property
    def sold_value_minus_commission(self):
        return self.sold_value * (
            1 - self.security_aggregation.security.STOCK_SALE_COMMISSION_RATE
        )

    @property
    def profit_from_sold_securities(self):
        return self.sold_value_minus_commission - (
            self.cost_per_share * self.sold_volume
        )

    @property
    def total_profit(self):
        return (
            self.profit_from_sold_securities
            + self.profit_from_held_securities_percentage
        )

    @property
    def average_sold_price(self):
        if self.sold_volume <= 0:
            return 0
        return self.sold_value / self.sold_volume
