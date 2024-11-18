from django.db import models
from django.utils.translation import gettext_lazy as _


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
    sold_volume_since_start = models.BigIntegerField()
    sold_value_since_start = models.BigIntegerField()

    @property
    def cost_per_share(self):
        return (
            self.cost / self.security_aggregation.total_volume
            if self.security_aggregation.total_volume > 0
            else 0
        )

    @property
    def average_sold_price(self):
        if self.sold_volume <= 0:
            return 0

        return self.sold_value / self.sold_volume

    @property
    def average_sold_price_since_start(self) -> int:
        sold_volume_since_start = self.sold_volume_since_start
        if sold_volume_since_start <= 0:
            return 0
        return int(self.sold_value_since_start / sold_volume_since_start)
