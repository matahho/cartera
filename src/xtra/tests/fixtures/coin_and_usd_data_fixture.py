import pytest
import datetime
from xtra.coin_and_usd_cache_service import (
    CoinAndUSDData,
)


@pytest.fixture
def mocked_coin_and_usd_data():
    return {
        datetime.date(2020, 1, 1)
        + datetime.timedelta(days=i): CoinAndUSDData(
            date=datetime.date(2020, 1, 1) + datetime.timedelta(days=i),
            free_usd=1000 + 10 * i,
            nima_usd=800 + 10 * i,
            bahar_azadi_coin=15000 + 20 * i,
        )
        for i in range(40)
    }


@pytest.fixture
def coin_and_usd_cache_get_range_mocked(mocked_coin_and_usd_data, mocker):
    mocked_data = mocker.patch(
        'xtra.coin_and_usd_cache_service.CoinAndUSDCacheService.get_range'
    )
    mocked_data.return_value = mocked_coin_and_usd_data
    return mocked_data
