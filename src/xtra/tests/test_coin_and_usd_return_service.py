import datetime
import pytest
from xtra.coin_and_usd_return_service import CoinAndUSDReturnService


@pytest.mark.django_db()
class TestCoinAndUSDReturnService:
    def test_someCachedCoinAndUSDDataExists_returnServiceIsCalled_returnDataIsReturned(
        self, coin_and_usd_cache_get_range_mocked, snapshot
    ):
        coin_and_usd_return_data = CoinAndUSDReturnService().get_return_of_a_period(
            initial_date=datetime.date(2020, 1, 1),
            slice_start_date=datetime.date(2020, 1, 10),
            slice_end_date=datetime.date(2020, 2, 1),
        )
        snapshot.assert_match(coin_and_usd_return_data)

    def test_someCachedCoinAndUSDDataExists_returnServiceIsCalledWithSameStartAndEndDates_noDataIsReturned(
        self, mocked_coin_and_usd_data, snapshot
    ):
        target_date = datetime.date(2020, 1, 7)
        coin_and_usd_return_data = CoinAndUSDReturnService().get_return_of_a_period(
            initial_date=target_date,
            slice_start_date=target_date,
            slice_end_date=target_date,
        )

        snapshot.assert_match(coin_and_usd_return_data)
