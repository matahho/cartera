import datetime
import logging

from django.conf import settings

from core.redis import redis_db

logger = logging.getLogger('django')


def get_price_of_security_for_a_date(security_enigma_id, date):
    cached_price = fetch_security_price_from_cache(security_enigma_id, date)
    if cached_price:
        return cached_price
    cached_price_of_closest_date = get_closest_date_price_for_a_security(
        security_enigma_id, date
    )
    if cached_price_of_closest_date:
        return cached_price_of_closest_date
    return None


def get_yesterday_price_of_security_for_a_date(security_enigma_id, date):
    cached_price = fetch_security_yesterday_price_from_cache(security_enigma_id, date)
    if cached_price:
        return cached_price
    yesterday = date - datetime.timedelta(days=1)
    close_price_of_yesterday = get_price_of_security_for_a_date(
        security_enigma_id, yesterday
    )
    if close_price_of_yesterday is not None:
        return close_price_of_yesterday
    return None


def get_closest_date_price_for_a_security(security_enigma_id, target_date):
    all_prices = redis_db.hgetall(security_enigma_id)
    if not all_prices:
        return None
    available_dates = []
    for date_str in all_prices.keys():
        date = datetime.datetime.strptime(
            date_str.decode('utf-8'), settings.DATE_STR_FORMAT
        ).date()
        if date < target_date:
            available_dates.append(date)
    if not available_dates:
        return None
    closest_date = min(available_dates, key=lambda x: abs((x - target_date).days))
    price = redis_db.hget(
        security_enigma_id, closest_date.strftime(settings.DATE_STR_FORMAT)
    )
    return int(price.decode('utf-8'))


def fetch_security_price_from_cache(security_enigma_id, date: datetime.date):
    date_str = date.strftime(settings.DATE_STR_FORMAT)
    cached_price = redis_db.hget(security_enigma_id, date_str)
    if cached_price is not None:
        cached_price = int(cached_price.decode('utf-8'))
    return cached_price


def fetch_security_yesterday_price_from_cache(security_enigma_id, date: datetime.date):
    date_str = date.strftime(settings.DATE_STR_FORMAT)
    cached_price = redis_db.hget(
        get_yesterday_price_cache_key_of_security(security_enigma_id), date_str
    )
    if cached_price is not None:
        return int(cached_price.decode('utf-8'))
    if not redis_db.hexists(
        get_yesterday_price_cache_key_of_security(security_enigma_id), date_str
    ):
        logger.critical(
            f'Yesterday price with cache key of {get_yesterday_price_cache_key_of_security(security_enigma_id)} '
            f'for date of {date_str} does not exists'
        )

    return None


def get_yesterday_price_cache_key_of_security(security_enigma_id):
    return f'yesterday_{security_enigma_id}'


def set_cache_close_price_of_a_security_for_a_date(
    security_enigma_id, date_str, close_price
):
    redis_db.hset(security_enigma_id, date_str, close_price)


def set_cache_yesterday_price_of_a_security_for_a_date(
    security_enigma_id, date_str, yesterday_price
):
    redis_db.hset(
        get_yesterday_price_cache_key_of_security(security_enigma_id),
        date_str,
        yesterday_price,
    )
