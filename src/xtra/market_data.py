import datetime
import json
import random
from typing import Optional

from dateutil.rrule import rrule, DAILY
from django.conf import settings

from core.redis import redis_db
from xtra.ttl_cache import ttl_cache

MARKET_INDICES_REDIS_KEY = 'market_indices'


class MarketData:
    def __init__(self, date: datetime.date, overall_index: int):
        self.date, self.overall_index = date, overall_index


@ttl_cache(ttl_in_seconds=3600 * 1)
def get_market_data():
    if settings.GENERATE_RANDOM_MARKET_INDICES:
        return generate_random_market_indices()
    return get_market_indices_from_cache()


def generate_random_market_indices():
    start_date = datetime.date(2020, 1, 1)
    end_date = datetime.datetime.today()
    generated_market_data = MarketData(start_date, 7_000)
    market_indices = []
    for date_time in rrule(DAILY, dtstart=start_date, until=end_date):
        generated_market_data = MarketData(
            date_time.date(),
            int(
                generated_market_data.overall_index
                * (1 + random.randint(-20, 25) / 1000)
            ),
        )
        market_indices.append(generated_market_data)
    return market_indices


def get_market_indices_from_cache():
    cached_market_indices = redis_db.lrange(MARKET_INDICES_REDIS_KEY, 0, -1)
    market_indices = []
    for market_data_json in cached_market_indices:
        market_data_dict = json.loads(market_data_json)
        market_data = MarketData(
            date=datetime.datetime.strptime(
                market_data_dict['report_date'], settings.DATE_STR_FORMAT
            ).date(),
            overall_index=market_data_dict['overall_index'],
        )
        market_indices.append(market_data)
    return market_indices


def replace_market_indices_to_cache(all_indices: list[dict]):
    temp_redis_key = 'TEMP_MARKET_INDICES'
    all_indices.sort(key=lambda x: x['report_date'])
    fill_missing_days_market_indices(all_indices)
    for market_index in all_indices:
        redis_db.rpush(temp_redis_key, json.dumps(market_index))
    redis_db.rename(temp_redis_key, MARKET_INDICES_REDIS_KEY)


def get_market_index_return_for_a_day(start_date, target_date):
    def get_market_index_for_a_date(
        target_date: datetime.date, market_data: list[MarketData]
    ) -> Optional[MarketData]:
        if not (market_data and target_date):
            return None
        available_market_data = []
        for item in market_data:
            if item.date <= target_date:
                available_market_data.append(item)
        if not available_market_data:
            return None
        closest_date_market_data = max(available_market_data, key=lambda x: x.date)

        return closest_date_market_data

    market_data = get_market_data()
    start_date_market_data = get_market_index_for_a_date(start_date, market_data)
    target_date_market_data = get_market_index_for_a_date(target_date, market_data)

    if not (start_date_market_data and target_date_market_data):
        return None
    return (
        target_date_market_data.overall_index - start_date_market_data.overall_index
    ) / target_date_market_data.overall_index


def fill_missing_days_market_indices(all_indices: list[dict]):
    start_date = datetime.datetime.strptime(
        all_indices[0]['report_date'], settings.DATE_STR_FORMAT
    ).date()
    end_date = datetime.datetime.strptime(
        all_indices[-1]['report_date'], settings.DATE_STR_FORMAT
    ).date()

    index_by_date = {
        datetime.datetime.strptime(
            index['report_date'], settings.DATE_STR_FORMAT
        ).date(): index['overall_index']
        for index in all_indices
    }

    missing_dates = [
        date
        for date in rrule(DAILY, dtstart=start_date, until=end_date)
        if date.date() not in index_by_date
    ]

    for date in missing_dates:
        previous_date = (date - datetime.timedelta(days=1)).date()
        while previous_date not in index_by_date:
            previous_date -= datetime.timedelta(days=1)
        closest_previous_index = index_by_date[previous_date]
        all_indices.append(
            {
                'report_date': date.strftime(settings.DATE_STR_FORMAT),
                'overall_index': closest_previous_index,
            }
        )

    all_indices.sort(key=lambda index: index['report_date'])


def get_market_index_return_for_a_period(start_date, end_date):
    market_data = get_market_data()
    return_data = []
    start_market_data = None
    start_index = 0
    for start_index in range(len(market_data)):
        if market_data[start_index].date >= start_date:
            start_market_data = market_data[start_index]
            return_data.append({'date': start_market_data.date, 'return': 0})
            break
    for date in rrule(DAILY, dtstart=start_date, until=end_date):
        try:
            md = market_data[start_index := start_index + 1]
        except IndexError:
            break
        return_data.append(
            {
                'date': md.date,
                'return': round(
                    (md.overall_index - start_market_data.overall_index)
                    / start_market_data.overall_index,
                    2,
                ),
            }
        )
    return return_data


def get_sliced_market_index_return(slice_start_date, slice_end_date):
    market_data = get_market_data()
    return_data = []
    start_market_data = market_data[0]
    start_index = 0
    for start_index in range(len(market_data)):
        if market_data[start_index].date >= slice_start_date:
            md = market_data[start_index]
            return_data.append(
                {
                    'date': md.date,
                    'return': round(
                        (md.overall_index - start_market_data.overall_index)
                        / start_market_data.overall_index
                    ),
                }
            )
            break

    for date in rrule(DAILY, dtstart=slice_start_date, until=slice_end_date):
        try:
            md = market_data[start_index := start_index + 1]
        except IndexError:
            break
        return_data.append(
            {
                'date': md.date,
                'return': round(
                    (md.overall_index - start_market_data.overall_index)
                    / start_market_data.overall_index,
                    2,
                ),
            }
        )
    return return_data
