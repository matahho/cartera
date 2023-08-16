from datetime import datetime
import logging

from django.db import models
from django.db.models import (
    ExpressionWrapper,
    Sum,
    IntegerField,
    F,
    Q,
)

from model_utils.models import TimeStampedModel

from securities.models import Security

logger = logging.getLogger('django')


class MarketDataHistory(TimeStampedModel):
    security = models.ForeignKey('securities.Security', on_delete=models.CASCADE)
    report_date = models.DateField(blank=True, null=True, db_index=True)
    last_trade_datetime = models.DateTimeField(blank=True, null=True)
    state = models.CharField(max_length=256, blank=True, null=True)
    close_price = models.IntegerField(blank=True, null=True)
    open_price = models.IntegerField(blank=True, null=True)
    last_price = models.IntegerField(blank=True, null=True)
    high_price = models.IntegerField(blank=True, null=True)
    low_price = models.IntegerField(blank=True, null=True)
    max_price = models.IntegerField(blank=True, null=True)
    min_price = models.IntegerField(blank=True, null=True)
    trades_value = models.BigIntegerField(blank=True, null=True)
    trades_volume = models.BigIntegerField(blank=True, null=True)
    trades_count = models.BigIntegerField(blank=True, null=True)
    shares_count = models.BigIntegerField(blank=True, null=True)
    submitted_shares_count = models.BigIntegerField(blank=True, null=True)
    base_volume = models.BigIntegerField(blank=True, null=True)
    yesterday_price = models.IntegerField(blank=True, null=True)
    adjusted_price = models.IntegerField(blank=True, null=True)

    def __str__(self):
        return f'{self.security.name} {self.report_date}'
    @property
    def last_trade_datetime_timestamp(self):
        return self.last_trade_datetime.timestamp()

    @property
    def last_price_changes(self):
        return self.last_price - self.yesterday_price

    @property
    def last_price_percentage_changes(self):
        result = (self.last_price_changes / self.yesterday_price) * 100
        return round(result, 2)

    @property
    def close_price_changes(self):
        return self.close_price - self.yesterday_price

    @property
    def close_price_percentage_changes(self):
        result = (self.close_price_changes / self.yesterday_price) * 100
        return round(result, 2)

    @property
    def report_date_timestamp(self):
        return datetime.strptime('{} {}'.format(
            self.report_date.strftime('%Y/%m/%d'), '00:00'), '%Y/%m/%d %H:%M'
        ).timestamp()

    @property
    def market_cap(self):
        try:
            return self.close_price * self.shares_count
        except TypeError:  # In case one of the params are None somehow.
            logger.exception(f'Calculating market cap for security {self.security.symbol} face error.')
            return 0

    @classmethod
    def total_market_cap(cls, just_fundamental_securities=False):
        queryset = cls.objects
        if just_fundamental_securities:
            queryset = queryset.filter(security__is_fundamental=True)

        last_market_data = queryset.filter(
            ~Q(Q(security__symbol__endswith='ح') | Q(security__symbol__contains=Security.OPTION_STRING)),
            security__is_active=True,
            security__security_type=Security.STOCK
        ).order_by('security_id', '-report_date').distinct(
            'security'
        ).values_list('id')

        return cls.objects.filter(
            id__in=last_market_data
        ).annotate(
            market_capacity=ExpressionWrapper(F('close_price') * F('shares_count'), output_field=IntegerField())
        ).aggregate(
            total_market_capacity=Sum('market_capacity')
        ).get('total_market_capacity')

    class Meta:
        verbose_name = 'market data histories'
        verbose_name_plural = 'market data histories'
        app_label = 'securities'
        ordering = ['id']
