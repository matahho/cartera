import datetime
from unittest import mock

import pytest
import pytz

from actions.buys.models import Buy
from securities.analyzer.strategies.security_strategy import StockStrategy
from securities.models import SecurityWithTradeMarket
from securities.trends.volume_trend import SecurityVolumeTrend


class TestSecurityVolumeTrend:
    @mock.patch('securities.price_v2.Price.get_price_of_security_for_a_date')
    @pytest.mark.django_db()
    def test_multipleBuyActionExists_getVolumeTrend_allOK(
        self, mocked_price, single_portfolio, determined_security
    ):
        mocked_price.side_effect = lambda sec_id, date: 1_000 + (date.day * 100)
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
