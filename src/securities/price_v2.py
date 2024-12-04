import logging
from functools import lru_cache

from django.conf import settings

from core.redis import price_redis_db
from core.singleton import SingletonMetaClass

logger = logging.getLogger('django')


class Price(metaclass=SingletonMetaClass):
    def get_price_of_security_for_a_date(self, security_enigma_id, date):
        prices_of_a_date = self._get_all_prices_of_a_date(date)
        return prices_of_a_date.get(security_enigma_id.encode())

    @lru_cache(maxsize=365)
    def _get_all_prices_of_a_date(self, date):
        date_str = date.strftime(settings.DATE_STR_FORMAT)
        return price_redis_db.hgetall(date_str)

    @lru_cache(maxsize=365)
    def _get_all_yesterday_prices_of_a_date(self, date):
        date_str = date.strftime(settings.DATE_STR_FORMAT)
        return price_redis_db.hgetall(date_str)

    def get_yesterday_price_of_security_for_a_date(self, security_enigma_id, date):
        all_yesterday_prices = self._get_all_yesterday_prices_of_a_date(date)
        return all_yesterday_prices.get(security_enigma_id.encode())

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
