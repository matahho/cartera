import datetime

from django.conf import settings
from redis import ResponseError

from core.redis import redis_db


def add_date_to_portfolio_manager_statistics_recalculation(user_enigma_id, date):
    portfolio_manager_key = get_portfolio_manager_statistics_recalculation_redis_key(
        user_enigma_id
    )
    date_str = date.strftime(settings.DATE_STR_FORMAT)
    redis_db.lpush(portfolio_manager_key, date_str)


def get_portfolio_manager_statistics_recalculation_redis_key(user_enigma_id):
    return f'portfolio-manager-stats-recalculate-{user_enigma_id}'


def get_and_flush_portfolio_manager_recalculation_dates(user_enigma_id):
    portfolio_manager_key = get_portfolio_manager_statistics_recalculation_redis_key(
        user_enigma_id
    )
    try:
        redis_list = (
            redis_db.lpop(portfolio_manager_key, redis_db.llen(portfolio_manager_key))
            or []
        )
    except ResponseError:
        redis_list = []
        while True:
            item = redis_db.lpop(portfolio_manager_key)
            if item is None:
                break
            redis_list.append(item)

    date_strs = [date.decode('utf-8') for date in redis_list]
    return [
        datetime.datetime.strptime(date, settings.DATE_STR_FORMAT).date()
        for date in date_strs
    ]
