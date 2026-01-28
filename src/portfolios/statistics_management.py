import datetime

from django.conf import settings
from redis import ResponseError

from core.redis import redis_db


def add_date_to_portfolio_statistics_recalculation(portfolio_uuid, date):
    portfolio_key = get_portfolio_statistics_recalculation_redis_key(portfolio_uuid)
    date_str = date.strftime(settings.DATE_STR_FORMAT)
    redis_db.lpush(portfolio_key, date_str)


def get_portfolio_statistics_recalculation_redis_key(portfolio_uuid):
    return f'portfolio-stats-recalculate-{portfolio_uuid}'


def get_and_flush_portfolio_recalculation_dates(portfolio_uuid):
    portfolio_key = get_portfolio_statistics_recalculation_redis_key(portfolio_uuid)
    try:
        redis_list = redis_db.lpop(portfolio_key, redis_db.llen(portfolio_key)) or []
    except ResponseError:
        redis_list = []
        while True:
            item = redis_db.lpop(portfolio_key)
            if item is None:
                break
            redis_list.append(item)
    date_strs = [date.decode('utf-8') for date in redis_list]
    return [
        datetime.datetime.strptime(date, settings.DATE_STR_FORMAT).date()
        for date in date_strs
    ]


def get_portfolio_recalculation_dates_count(portfolio_uuid):
    portfolio_key = get_portfolio_statistics_recalculation_redis_key(portfolio_uuid)
    return redis_db.llen(portfolio_key) or 0
