from functools import cached_property

from django.db import models
from django.db.models import Sum
from django.utils.translation import gettext_lazy as _

from actions.buys.models import Buy
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit
from portfolios.preferences_utils import get_portfolio_preferences
from securities import price
from securities.models import Security


class SecurityPerformance(models.Model):
    security_aggregation = models.OneToOneField(
        to='securities.SecurityAggregation',
        verbose_name=_('Security aggregation'),
        related_name='security_performance',
        on_delete=models.CASCADE,
    )
    cost = models.BigIntegerField()
    sold_volume = models.BigIntegerField()
    sold_value = models.BigIntegerField()
    datetime = models.DateTimeField(
        _('Datetime'),
        auto_now=True,
    )

    def _get_commission_rate(self):
        if hasattr(self, '_cached_commission_rate') and self._cached_commission_rate:
            return self._cached_commission_rate
        self._cached_commission_rate = get_portfolio_preferences(
            portfolio=self.security_aggregation.portfolio, date=self.datetime.date()
        ).stock_sale_commission_rate
        return self._cached_commission_rate

    @property
    def value_minus_commission(self):
        return self.value * (1 - self._get_commission_rate())

    @property
    def value(self):
        return self.security_aggregation.total_volume * (
            price.get_price_of_security_for_a_date(
                self.security_aggregation.security.enigma_id, self.datetime.date()
            )
            or Security.SECURITY_NOMINAL_PRICE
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
        yesterday_price = (
            price.get_yesterday_price_of_security_for_a_date(
                self.security_aggregation.security.enigma_id,
                self.datetime.date(),
            )
            or Security.SECURITY_NOMINAL_PRICE
        )

        return (
            self.value - (self.security_aggregation.total_volume * yesterday_price)
        ) * (1 - self._get_commission_rate())

    @property
    def break_even_price(self):
        return self.cost_per_share / (1 - self._get_commission_rate())

    @property
    def held_security_profit(self):
        return self.value_minus_commission - self.cost

    @property
    def profit_from_held_securities_percentage(self):
        return (self.held_security_profit / self.cost * 100) if self.cost != 0 else 0

    @property
    def sold_value_minus_commission(self):
        return self.sold_value * (1 - self._get_commission_rate())

    @property
    def profit_from_sold_securities(self):
        return self.sold_value_minus_commission - (
            self.cost_per_share * self.sold_volume
        )

    @property
    def total_profit(self):
        return self.profit_from_sold_securities + self.held_security_profit

    @property
    def average_sold_price(self):
        if self.sold_volume <= 0:
            return 0

        return self.sold_value / self.sold_volume

    @property
    def sold_volume_since_start(self) -> int:
        return self.aggregated_sales.get('total_sold_volume') or 0

    @property
    def sold_value_since_start(self) -> int:
        return self.aggregated_sales.get('total_sold_value') or 0

    @property
    def sold_value_minus_commission_since_start(self) -> int:
        return self.sold_value_since_start * (1 - self._get_commission_rate())

    @property
    def total_profit_since_start(self) -> int:
        return (
            self.held_security_profit
            + self.profit_from_sold_securities_minus_commission_since_start
        )

    @cached_property
    def profit_from_sold_securities_minus_commission_since_start(self) -> int:
        bought_value = (
            Buy.objects.filter(
                portfolio=self.security_aggregation.portfolio,
                security=self.security_aggregation.security,
                datetime__lte=self.datetime,
            ).aggregate(total_spent=Sum('total_value'))['total_spent']
            or 0
        )

        deposit_value = (
            SecurityDeposit.objects.filter(
                portfolio=self.security_aggregation.portfolio,
                security=self.security_aggregation.security,
                datetime__lte=self.datetime,
            ).aggregate(total_spent=Sum('total_paid_amount'))['total_spent']
            or 0
        )

        total_spent = bought_value + deposit_value

        return (
            self.value_minus_commission
            + self.sold_value_since_start
            - total_spent
            - self.held_security_profit
        )

    @property
    def aggregated_sales(self):
        return Sale.objects.filter(
            portfolio=self.security_aggregation.portfolio,
            security=self.security_aggregation.security,
            datetime__lte=self.datetime,
        ).aggregate(
            total_sold_volume=Sum('volume'), total_sold_value=Sum('total_value')
        )

    @property
    def average_sold_price_since_start(self) -> int:
        sold_volume_since_start = self.sold_volume_since_start
        if sold_volume_since_start <= 0:
            return 0
        return int(self.sold_value_since_start / sold_volume_since_start)
