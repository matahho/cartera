import uuid

from django.db import models
from django.db.models import Q
from model_utils.models import TimeStampedModel


class StockBondSecuritiesManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(security_type__in=[Security.STOCK, Security.BOND], is_active=True)


class ExcludeOptionSecuritiesManger(StockBondSecuritiesManager):
    def get_queryset(self):
        return super().get_queryset().filter(~Q(symbol__endswith='ح'), is_active=True)


class Security(TimeStampedModel):
    STOCK = 1
    OUT_OF_EXCHANGE = 2
    BOND = 3
    SECURITY_TYPE_CHOICES = (
        (STOCK, 'Stock'),
        (OUT_OF_EXCHANGE, 'Out of exchange'),
        (BOND, 'Bond'),
    )

    name = models.CharField(max_length=256)
    symbol = models.CharField(max_length=256)
    symbol_12chars = models.CharField(max_length=256)
    symbol_5chars = models.CharField(max_length=256)
    identifier = models.BigIntegerField(unique=True, db_index=True, blank=True, null=True)
    security_type = models.IntegerField(choices=SECURITY_TYPE_CHOICES, default=STOCK)
    is_investing = models.BooleanField(default=False)
    is_fundamental = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    uuid = models.UUIDField(default=uuid.uuid4, unique=True)
    no_duplicate_weight = models.FloatField(default=1)

    objects = models.Manager()
    stock_bond_securities = StockBondSecuritiesManager()
    exclude_option_securities = ExcludeOptionSecuritiesManger()

    def __str__(self):
        return f'{self.name} ({self.symbol})'

    class Meta:
        verbose_name = 'securities'
        verbose_name_plural = 'securities'
        ordering = ['id']
