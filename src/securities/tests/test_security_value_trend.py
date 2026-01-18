import datetime
from unittest import mock

import pytest

from securities.analyzer.strategies.security_strategy import StockStrategy
from securities.models import SecurityWithTradeMarket
from securities.trends.value_trend import SecurityValueTrend


class TestSecurityValueTrend:
    @mock.patch('securities.price_v2.Price.get_price_of_security_for_a_date')
    @pytest.mark.django_db()
    def test_oneBuyActionExists_getValueTrend_allOK(
        self, mocked_price, single_portfolio, fixed_datetime_buy
    ):
        mocked_price.side_effect = lambda sec_id, date: 1_000 + (date.day * 100)
        end_datetime = fixed_datetime_buy.datetime + datetime.timedelta(days=10)

        security_with_trade_market = SecurityWithTradeMarket.objects.get(
            id=fixed_datetime_buy.security_id,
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
        for item in trend:
            assert item.cost == 90_000
            assert item.value == (1_000 + (item.datetime.date().day * 100)) * 100
