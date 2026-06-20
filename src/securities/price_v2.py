import datetime
import logging
from functools import lru_cache

from dateutil.rrule import rrule, DAILY
from django.conf import settings
from django.utils import timezone

from core.redis import price_redis_db
from core.singleton import SingletonMetaClass
from xtra.ttl_cache import ttl_cache

logger = logging.getLogger('django')
PREFETCHED_CLOSE_PRICE_CACHE_MISS = object()


class Price(metaclass=SingletonMetaClass):
    def __init__(self):
        self._prefetched_close_price_cache = {}

    def get_price_of_security_for_a_date(self, security_enigma_id, date):
        if date == timezone.now().date():
            prices_of_a_date = self._get_today_all_prices()
        else:
            prefetched_price = self._get_prefetched_close_price_of_security_for_a_date(
                security_enigma_id, date
            )
            if prefetched_price is not PREFETCHED_CLOSE_PRICE_CACHE_MISS:
                if prefetched_price:
                    return int(prefetched_price)
                return None
            logger.info(
                f'Missed price cache: {security_enigma_id} - {date.isoformat()}'
            )
            prices_of_a_date = self._get_all_prices_of_a_date(date)
        price = prices_of_a_date.get(security_enigma_id.encode())
        if price:
            return int(price)
        return None

    def get_close_price_of_a_security_for_a_range_date(
        self, security_enigma_id, start_date, end_date
    ):
        pipeline = price_redis_db.pipeline()
        date_str_list = []
        for date_time in rrule(DAILY, dtstart=start_date, until=end_date):
            date_str = date_time.date().strftime(settings.DATE_STR_FORMAT)
            date_str_list.append(date_str)
            pipeline.hget(date_str, security_enigma_id.encode())
        price_list = pipeline.execute()
        price_dict = {}
        for i in range(len(date_str_list)):
            price_dict[date_str_list[i]] = price_list[i]
        return price_dict

    def prewarm_close_price_cache(self, start_date, end_date, security_enigma_ids):
        pipeline = price_redis_db.pipeline()
        cache_keys = []
        for date_time in rrule(DAILY, dtstart=start_date, until=end_date):
            date_str = date_time.date().strftime(settings.DATE_STR_FORMAT)
            for security_enigma_id in security_enigma_ids:
                cache_keys.append((date_str, security_enigma_id))
                pipeline.hget(date_str, security_enigma_id)
        price_list = pipeline.execute()
        for index, cache_key in enumerate(cache_keys):
            date_str, security_enigma_id = cache_key
            if date_str not in self._prefetched_close_price_cache:
                self._prefetched_close_price_cache[date_str] = {}
            self._prefetched_close_price_cache[date_str][security_enigma_id] = (
                price_list[index]
            )

    def clear_prefetched_close_price_cache(self):
        self._prefetched_close_price_cache = {}

    def get_yesterday_price_of_a_security_for_a_range_date(
        self, security_enigma_id, start_date, end_date
    ):
        pipeline = price_redis_db.pipeline()
        date_str_list = []
        for date_time in rrule(DAILY, dtstart=start_date, until=end_date):
            date = date_time.date()
            date_str = date.strftime(settings.DATE_STR_FORMAT)
            date_str_list.append(date_str)
            key = self._get_yesterday_price_cache_key_of_a_date(date)
            pipeline.hget(key, security_enigma_id.encode())
        price_list = pipeline.execute()
        price_dict = {}
        close_prices_of_previous_day = (
            self.get_close_price_of_a_security_for_a_range_date(
                security_enigma_id,
                start_date - datetime.timedelta(days=1),
                end_date - datetime.timedelta(days=1),
            )
        )
        for i in range(len(date_str_list)):
            yesterday_price = price_list[i]
            if yesterday_price is None:
                yesterday = datetime.date.fromisoformat(
                    date_str_list[i]
                ) - datetime.timedelta(days=1)
                yesterday_price = close_prices_of_previous_day[yesterday.isoformat()]
            price_dict[date_str_list[i]] = yesterday_price
        return price_dict

    @lru_cache(maxsize=365)
    def _get_all_prices_of_a_date(self, date):
        date_str = date.strftime(settings.DATE_STR_FORMAT)
        return price_redis_db.hgetall(date_str)

    @ttl_cache(ttl_in_seconds=3 * 60)
    def _get_today_all_prices(self):
        date_str = timezone.now().date().strftime(settings.DATE_STR_FORMAT)
        return price_redis_db.hgetall(date_str)

    @lru_cache(maxsize=365)
    def _get_all_yesterday_prices_of_a_date(self, date):
        cache_key = self._get_yesterday_price_cache_key_of_a_date(date)
        return price_redis_db.hgetall(cache_key)

    @ttl_cache(ttl_in_seconds=3 * 60)
    def _get_today_all_yesterday_prices(self):
        cache_key = self._get_yesterday_price_cache_key_of_a_date(timezone.now().date())
        return price_redis_db.hgetall(cache_key)

    def get_yesterday_price_of_security_for_a_date(self, security_enigma_id, date):
        if date == timezone.now().date():
            all_yesterday_prices = self._get_today_all_yesterday_prices()
        else:
            all_yesterday_prices = self._get_all_yesterday_prices_of_a_date(date)
        price = all_yesterday_prices.get(
            security_enigma_id.encode()
        ) or self.get_price_of_security_for_a_date(
            security_enigma_id, date - datetime.timedelta(days=1)
        )
        if price:
            return int(price)
        return None

    def _get_yesterday_price_cache_key_of_a_date(self, date):
        date_str = date.strftime(settings.DATE_STR_FORMAT)
        return f'yesterday_{date_str}'

    def set_cache_close_price_of_a_security_for_a_date(
        self, date, security_enigma_id, close_price
    ):
        date_str = date.strftime(settings.DATE_STR_FORMAT)
        if not close_price:
            close_price = ''
        price_redis_db.hset(date_str, security_enigma_id, close_price)

    def set_cache_yesterday_price_of_a_security_for_a_date(
        self, date, security_enigma_id, yesterday_price
    ):
        if not yesterday_price:
            yesterday_price = ''
        price_redis_db.hset(
            self._get_yesterday_price_cache_key_of_a_date(date),
            security_enigma_id,
            yesterday_price,
        )

    def set_cache_close_price_for_multiple_days_of_a_security(
        self, security_enigma_id, mapping
    ):
        self._clean_price_mapping(mapping)
        pipeline = price_redis_db.pipeline()
        for date, close_price in mapping.items():
            date_str = date.strftime(settings.DATE_STR_FORMAT)
            pipeline.hset(date_str, security_enigma_id, close_price)
        pipeline.execute()

    def set_cache_yesterday_price_for_multiple_days_of_a_security(
        self, security_enigma_id, mapping
    ):
        self._clean_price_mapping(mapping)
        pipeline = price_redis_db.pipeline()
        for date, yesterday_price in mapping.items():
            key = self._get_yesterday_price_cache_key_of_a_date(date)
            pipeline.hset(key, security_enigma_id, yesterday_price)
        pipeline.execute()

    def _clean_price_mapping(self, mapping):
        for k, v in mapping.items():
            if not v:
                mapping[k] = ''

    def set_cache_close_price_of_multiple_securities_for_a_date(
        self, date, security_price_mapping
    ):
        self._clean_price_mapping(security_price_mapping)
        date_str = date.strftime(settings.DATE_STR_FORMAT)
        price_redis_db.hset(name=date_str, mapping=security_price_mapping)

    def set_cache_yesterday_price_for_multiple_securities_for_a_date(
        self,
        date,
        security_yesterday_price_mapping,
    ):
        self._clean_price_mapping(security_yesterday_price_mapping)
        price_redis_db.hset(
            name=self._get_yesterday_price_cache_key_of_a_date(date),
            mapping=security_yesterday_price_mapping,
        )

    def _get_prefetched_close_price_of_security_for_a_date(
        self, security_enigma_id, date
    ):
        date_str = date.strftime(settings.DATE_STR_FORMAT)
        prices_of_a_date = self._prefetched_close_price_cache.get(date_str)
        if prices_of_a_date is None:
            return PREFETCHED_CLOSE_PRICE_CACHE_MISS
        if security_enigma_id not in prices_of_a_date:
            return PREFETCHED_CLOSE_PRICE_CACHE_MISS
        return prices_of_a_date[security_enigma_id]
