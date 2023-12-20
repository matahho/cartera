from django.db import models
from django.utils.translation import gettext_lazy as _

from actions.models import BaseAction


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

    def accept(self, visitor: BaseAction, volume, cost, sold_volume, sold_value):
        return visitor.visit_security_performance(
            self, volume, cost, sold_volume, sold_value
        )

    def calculate_change_by_buy(self, buy, volume, cost, sold_volume, sold_value):
        cost += buy.price * buy.volume
        volume += buy.volume

        return volume, cost, sold_volume, sold_value

    def calculate_change_by_sale(self, sale, volume, cost, sold_volume, sold_value):
        cost *= 1 - (sale.volume / volume)
        volume -= sale.volume
        sold_volume += sale.volume
        sold_value += sale.volume * sale.price

        return volume, cost, sold_volume, sold_value

    def calculate_change_by_capital_raise(
        self, capital_raise, volume, cost, sold_volume, sold_value
    ):
        volume += (
            capital_raise.owned_share_count_before_raise
            * (
                capital_raise.accumulated_profit_amount
                + capital_raise.retained_earnings_amount
                + capital_raise.revaluation_amount
                + capital_raise.share_premium_amount
            )
            / capital_raise.market_cap_before_raise
        )

        return volume, cost, sold_volume, sold_value
