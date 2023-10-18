import datetime
import random

from dateutil.rrule import rrule, DAILY
from django.utils.translation import gettext_lazy as _
from rest_framework.exceptions import ValidationError


class MarketData:
    def __init__(self, date, index_value):
        self.date, self.index_value = date, index_value


def get_market_data():
    def _generate_random_market_data():
        start_date = datetime.date(2020, 1, 1)
        end_date = datetime.datetime.today()
        generated_market_data = MarketData(start_date, 7_000)
        market_date = []
        for date_time in rrule(DAILY, dtstart=start_date, until=end_date):
            generated_market_data = MarketData(
                date_time.date(),
                generated_market_data.index_value
                * (1 + random.randint(-20, 25) / 1000),
            )
            market_date.append(generated_market_data)
        return market_date

    return _generate_random_market_data()


def get_market_index_return_for_a_day(start_date, target_date):
    market_data = get_market_data()
    try:
        start_date_market_data = next(
            (item for item in market_data if item.date == start_date)
        )
    except StopIteration:
        raise ValidationError(_('Wrong start date for market index return'))
    try:
        target_date_market_data = next(
            (item for item in market_data if item.date == target_date)
        )
    except StopIteration:
        raise ValidationError(_('Wrong target date for market index return'))
    return (
        target_date_market_data.index_value - start_date_market_data.index_value
    ) / target_date_market_data.index_value
