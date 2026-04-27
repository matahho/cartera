import datetime
from unittest import mock

import pytest
from dateutil.rrule import rrule, DAILY
from django.conf import settings

from securities.analyzer.strategies.security_strategy import StockStrategy
from securities.reports.trends.value_trend import SecurityValueTrend
from securities.repository import SecurityRepository


class TestSecurityValueTrend:
    @mock.patch(
        'securities.price_v2.Price.get_close_price_of_a_security_for_a_range_date',
        lambda obj, sec_id, s_date, e_date: {
            date_time.date().strftime(settings.DATE_STR_FORMAT): (
                1_000 + (date_time.day * 100)
            )
            for date_time in rrule(DAILY, dtstart=s_date, until=e_date)
        },
    )
    @mock.patch(
        'securities.price_v2.Price.get_yesterday_price_of_a_security_for_a_range_date',
        lambda obj, sec_id, s_date, e_date: {
            date_time.date().strftime(settings.DATE_STR_FORMAT): 1_000
            + ((date_time.day - 1) * 100)
            for date_time in rrule(DAILY, dtstart=s_date, until=e_date)
        },
    )
    @pytest.mark.django_db()
    def test_oneBuyActionExists_getValueTrend_allOK(
        self, single_portfolio, fixed_datetime_buy
    ):
        end_datetime = fixed_datetime_buy.datetime + datetime.timedelta(days=10)

        security_with_trade_market = SecurityRepository().get_by_id(
            fixed_datetime_buy.security_id
        )
        val_trend = SecurityValueTrend(
            portfolio=single_portfolio,
            security_with_trade_market=security_with_trade_market,
            start_datetime=fixed_datetime_buy.datetime,
            end_datetime=end_datetime,
            performance_strategy=StockStrategy(
                security=security_with_trade_market,
                target_datetime=end_datetime,
                filter_kwargs={'portfolio': single_portfolio},
            ),
        )
        trend = val_trend.get_trend()
        for performance in trend:
            assert performance.cost == 90_000
            assert (
                performance.value
                == (1_000 + (performance.target_datetime.date().day * 100)) * 100
            )
