import datetime

import pytest
from django.utils import timezone

from securities.models import SecurityWithTradeMarket
from securities.models.market_change_log import MarketChoice


class TestSecurityWithMarketModel:
    @pytest.mark.django_db()
    def test_securityWithMultipleMarketExists_getMarketDataCalled_correctMarketReturned(
        self, security_with_multiple_market_change, django_assert_max_num_queries
    ):
        with django_assert_max_num_queries(2):
            security = SecurityWithTradeMarket.objects.first()
            assert (
                security.get_trade_market(datetime.date(2019, 1, 1))
                == MarketChoice.FARA_BOURSE
            )

            assert (
                security.get_trade_market(datetime.date(2001, 1, 1))
                == MarketChoice.BOURSE
            )

            assert (
                security.get_trade_market(datetime.date(2021, 10, 9))
                == MarketChoice.FARA_BOURSE
            )

            assert (
                security.get_trade_market(datetime.date(2021, 10, 10))
                == MarketChoice.BOURSE
            )

            assert (
                security.get_trade_market(timezone.now().date()) == MarketChoice.BOURSE
            )

    @pytest.mark.django_db
    def test_multipleSecuritiesExists_getMarketOfEachOneCalled_correctMarketReturned(
        self,
        multiple_securities_with_multiple_market_changes,
        django_assert_max_num_queries,
    ):
        secs = list(SecurityWithTradeMarket.objects.all().order_by('created'))
        with django_assert_max_num_queries(2):
            assert (
                secs[0].get_trade_market(timezone.now().date()) == MarketChoice.BOURSE
            )
            assert (
                secs[0].get_trade_market(datetime.date(2017, 10, 1))
                == MarketChoice.FARA_BOURSE
            )
            assert (
                secs[1].get_trade_market(datetime.date(2020, 10, 1))
                == MarketChoice.BOURSE
            )
            assert (
                secs[3].get_trade_market(datetime.date(2022, 10, 1))
                == MarketChoice.BOURSE
            )
            assert (
                secs[2].get_trade_market(datetime.date(2019, 10, 10))
                == MarketChoice.FARA_BOURSE
            )
            assert (
                secs[4].get_trade_market(datetime.date(2022, 10, 10))
                == MarketChoice.FARA_BOURSE
            )
