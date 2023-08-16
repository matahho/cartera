import uuid
from typing import Callable
from functools import wraps

from django.core.exceptions import ObjectDoesNotExist
from django.db import models
from django.core.cache import cache
from django.db.models import Q
from model_utils.models import TimeStampedModel

from securities.utils import get_prices_cache_key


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

    def get_live_or_db_attribute(self, live_json, key):
        """
        Only if the live data is None, the value of method should return, otherwise the live data should return, even if
        it's zero.
        """
        if live_json.get(key) is not None:
            return live_json.get(key)

        return getattr(self, key)

    def live_price(f: Callable):
        """
        For price methods, if there is a live price, that should return.
        """

        @wraps(f)
        def wrapper(self):
            cache_price = self.get_cache_price()
            if cache_price:
                property_name = f.__name__

                if property_name == 'last_price_comprehensive':
                    return self.get_live_or_db_attribute(cache_price, 'last_price'), self.get_live_or_db_attribute(
                        cache_price, 'last_price_changes'
                    ), self.get_live_or_db_attribute(cache_price, 'last_price_percentage_changes')

                if property_name == 'close_price_comprehensive':
                    return self.get_live_or_db_attribute(cache_price, 'close_price'), self.get_live_or_db_attribute(
                        cache_price, 'close_price_changes'
                    ), self.get_live_or_db_attribute(cache_price, 'close_price_percentage_changes')

                # The Presto back-end send live-prices only for open and tradeable securities, so if the cache price
                # exists for a security, it's enough.
                if property_name == 'status':
                    return True

                if cache_price.get(property_name) is not None:
                    return cache_price.get(property_name)

            return f(self)

        return wrapper

    def prefetch_price(f: Callable):
        comprehensive_guide = {
            'last_price_comprehensive': 'last_price',
            'close_price_comprehensive': 'close_price'
        }

        @wraps(f)
        def wrapper(self):
            property_name = f.__name__

            try:
                market_data_object = self.market_data[0]

                if property_name in comprehensive_guide.keys():
                    price = getattr(market_data_object, comprehensive_guide[property_name])
                    yesterday_price = market_data_object.yesterday_price

                    changes = price - yesterday_price
                    percentage_changes = changes / yesterday_price * 100

                    return price, changes, percentage_changes
                else:
                    return getattr(market_data_object, property_name)
            except AttributeError as e:
                # For the comprehensive properties the prefetch is required and the error should be raised if it hasn't
                # been prefetch.
                if property_name in comprehensive_guide.keys():
                    raise e
            except IndexError:
                # For the comprehensive properties, zero values should return if there isn't market data for that
                # security.
                if property_name in comprehensive_guide.keys():
                    return 1000, 0, 0

            return f(self)

        return wrapper

    @property
    @live_price
    @prefetch_price
    def shares_count(self) -> int:
        try:
            last_market_data_history = self.marketdatahistory_set.only('shares_count').latest('report_date')
            return last_market_data_history.shares_count
        except ObjectDoesNotExist:
            return 100000  # default value

    @property
    def submitted_shares_count(self):
        try:
            last_market_data_history = self.marketdatahistory_set.only('submitted_shares_count', 'shares_count').latest(
                'report_date'
            )
            return last_market_data_history.submitted_shares_count or last_market_data_history.shares_count
        except ObjectDoesNotExist:
            return 100000  # default value

    @property
    @live_price
    @prefetch_price
    def yesterday_price(self) -> int:
        try:
            last_market_data_history = self.marketdatahistory_set.only('yesterday_price').latest('report_date')
            return last_market_data_history.yesterday_price
        except ObjectDoesNotExist:
            return 100000  # default value

    @property
    @live_price
    @prefetch_price
    def last_price(self) -> int:
        try:
            last_market_data_history = self.marketdatahistory_set.only('last_price').latest('report_date')
            return last_market_data_history.last_price
        except ObjectDoesNotExist:
            return 100000  # default value

    @property
    @live_price
    def last_price_changes(self):
        return self.last_price - self.yesterday_price

    @property
    @live_price
    def last_price_percentage_changes(self):
        return (self.last_price_changes / self.yesterday_price) * 100

    @property
    @live_price
    @prefetch_price
    def last_price_comprehensive(self):
        """
        An all-in-one functions that returns `last_price`,
        `last_price_changes`, and `last_price_percentage_changes` at once.

        Note: You must prefetch the latest market data history into the field "market_data" before calling this property
        or call caching_live_prices.
        """
        pass

    @property
    @live_price
    @prefetch_price
    def close_price(self) -> int:
        try:
            last_market_data_history = self.marketdatahistory_set.only('close_price').latest('report_date')
            return last_market_data_history.close_price
        except ObjectDoesNotExist:
            return 100000  # default value

    @property
    @live_price
    def close_price_changes(self):
        return self.close_price - self.yesterday_price

    @property
    @live_price
    def close_price_percentage_changes(self):
        return (self.close_price_changes / self.yesterday_price) * 100

    @property
    @live_price
    @prefetch_price
    def close_price_comprehensive(self):
        """
        An all-in-one functions that returns
        `close_price`, `close_price_changes`, and `close_price_percentage_changes` at once.

        Note: You must prefetch the latest market data history into the field "market_data" before calling this property
        or call caching_live_prices.
        """
        pass

    @property
    def eps(self):
        return 1  # default value

    @property
    def net_profit(self):
        return self.shares_count * self.eps

    @property
    def price_per_eps(self):
        return self.last_price / self.eps

    @property
    @live_price
    def status(self):
        """
        Shows if the security is tradeable or not from cache data.
        """
        return False

    @classmethod
    def get_price(cls, security, with_close_price=True):
        """
        get a security price by close price or last price
        :param security: the security which we want to get its price
        :param with_close_price: indicates that should we get close price or not
        :return:
        """
        if with_close_price:
            price = security.close_price
        else:
            price = security.last_price

        return price

    def get_cache_price(self):
        return cache.get(get_prices_cache_key(self.symbol_12chars))

    def __str__(self):
        return f'{self.name} ({self.symbol})'

    class Meta:
        verbose_name = 'securities'
        verbose_name_plural = 'securities'
        ordering = ['id']
