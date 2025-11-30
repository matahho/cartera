import datetime
import pytest
from xtra.market_data_cache_service import AllMarketIndicesData


@pytest.fixture
def mocked_market_indices_data():
    return {
        datetime.date(2020, 1, 1)
        + datetime.timedelta(days=i): AllMarketIndicesData(
            date=datetime.date(2020, 1, 1) + datetime.timedelta(days=i),
            overall_index=1100 + i * 10,
            equal_weighted_index=1200 + i * 10,
            free_float_indicator=1300 + i * 10,
            no_duplicate_indicator=1400 + i * 10,
            enigma_indicator=1500 + i * 10,
        )
        for i in range(40)
    }


@pytest.fixture
def market_indices_get_range_mocked(mocked_market_indices_data, mocker):
    mocked_data = mocker.patch(
        'xtra.market_data_cache_service.MarketIndicesCacheService.get_range'
    )
    mocked_data.return_value = mocked_market_indices_data
    return mocked_data
