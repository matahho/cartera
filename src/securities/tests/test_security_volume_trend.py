import datetime
from unittest import mock

import pytest
import pytz
from dateutil.rrule import DAILY, rrule
from django.conf import settings

from actions.buys.models import Buy
from securities.analyzer.strategies.security_strategy import StockStrategy
from securities.models import SecurityWithTradeMarket
from securities.trends.volume_trend import SecurityVolumeTrend


class TestSecurityVolumeTrend:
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
    def test_multipleBuyActionExists_getVolumeTrend_allOK(
        self, single_portfolio, determined_security
    ):
        datetime_obj = datetime.datetime(2026, 1, 1, 12, 0, 0, tzinfo=pytz.utc)
        end_datetime = datetime_obj + datetime.timedelta(days=10)

        for i in range(4):
            Buy.objects.create_manual(
                volume=100,
                inoperative_price=900,
                total_value=900 * 100,
                security=determined_security,
                datetime=datetime_obj,
                portfolio=single_portfolio,
            )

        security_with_trade_market = SecurityWithTradeMarket.objects.get(
            id=determined_security.id,
        )
        val_trend = SecurityVolumeTrend(
            portfolio=single_portfolio,
            security_with_trade_market=security_with_trade_market,
            start_datetime=datetime_obj,
            end_datetime=end_datetime,
            performance_strategy=StockStrategy(
                security=security_with_trade_market,
                target_datetime=end_datetime,
                filter_kwargs={'portfolio': single_portfolio},
            ),
        )
        trend = val_trend.get_trend()
        action = trend[0]['action']
        performance = trend[0]['performance']
        volume_change = trend[0]['volume_change']
        assert performance.security_aggregation.total_volume == 4 * 100
        assert performance.cost == 4 * 100 * 900
        assert volume_change == 400
        assert action.action_type == 'buy'
