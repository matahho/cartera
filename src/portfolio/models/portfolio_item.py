import uuid
from compositefk.fields import CompositeForeignKey

from django.db import models
from django.db.models import Q
from model_utils.models import TimeStampedModel

from portfolio.models import Portfolio
from securities.models import Security


class PortfolioItemManager(models.Manager):
    def not_sold(self, security=None):
        queryset = self.filter(~Q(volume=0))
        if security:
            return queryset.filter(security_id=security.id)

        return queryset


class PortfolioItem(TimeStampedModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    security_id = models.IntegerField()
    security = CompositeForeignKey(
        Security,
        on_delete=models.PROTECT,
        related_name='portfolio_items',
        to_fields={'id': 'security_id'},
    )
    portfolio = models.ForeignKey(
        Portfolio,
        on_delete=models.CASCADE,
        related_name='portfolio_items',
    )

    volume = models.BigIntegerField(default=0)
    untradeable_volume = models.BigIntegerField(default=0)

    cost = models.BigIntegerField(default=0)
    average_sold_value = models.FloatField(default=0)
    sold_quantity = models.BigIntegerField(default=0)

    # dividend = volume in date of assembly dividend meeting held * registered dividend per share
    dividend = models.IntegerField(default=0)
    is_dividend_paid = models.BooleanField(default=False)

    objects = PortfolioItemManager()

    def __str__(self):
        return f'{self.portfolio} - {self.security}'

    def change_volume(self, volume_to_change):
        self.volume += volume_to_change

        return self.volume
