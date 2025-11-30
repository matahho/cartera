import datetime
import pytest
from xtra.market_indices_return_service import MarketIndicesReturnService


@pytest.mark.django_db()
class TestMarketIndicesReturnService:
    def test_someCachedMarketIndicesExists_marketReturnServiceIsCalled_returnDataIsReturned(
        self, market_indices_get_range_mocked, snapshot
    ):
        coin_and_usd_return_data = MarketIndicesReturnService().get_return_of_a_period(
            initial_date=datetime.date(2020, 1, 1),
            slice_start_date=datetime.date(2020, 1, 10),
            slice_end_date=datetime.date(2020, 2, 1),
        )
        snapshot.assert_match(coin_and_usd_return_data)

    def test_someCachedMarketIndicesExists_marketReturnServiceIsCalledWithSameStartAndEndDates_noDataIsReturned(
        self, mocked_market_indices_data, snapshot
    ):
        target_date = datetime.date(2020, 1, 7)
        coin_and_usd_return_data = MarketIndicesReturnService().get_return_of_a_period(
            initial_date=target_date,
            slice_start_date=target_date,
            slice_end_date=target_date,
        )

        snapshot.assert_match(coin_and_usd_return_data)
