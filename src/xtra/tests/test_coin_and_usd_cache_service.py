import datetime
import pytest
from xtra.coin_and_usd_cache_service import (
    CoinAndUSDData,
    CoinAndUSDDataPopulator,
)


@pytest.mark.django_db()
class TestCoinAndUSDCacheService:
    def test_unsortedCoinAndUSDDataArrive_convertToMappedDataIsCalled_mappedDataIsReturned(
        self, snapshot
    ):
        coin_and_usd_api_response = [
            {
                'free_dollar': 8040.0,
                'nima_dollar': None,
                'bahar_azadi_coin': None,
                'report_date': '2001-03-27',
            },
            {
                'free_dollar': 8050.0,
                'nima_dollar': None,
                'bahar_azadi_coin': None,
                'report_date': '2001-03-26',
            },
            {
                'free_dollar': 8020.0,
                'nima_dollar': None,
                'bahar_azadi_coin': None,
                'report_date': '2001-03-24',
            },
        ]
        data_populator = CoinAndUSDDataPopulator()
        mapped_data = data_populator._get_mapped_data_from_api_response(
            coin_and_usd_api_response
        )
        snapshot.assert_match(mapped_data)

    def test_mappedCoinAndUSDDataArriveWithEmptyHolidays_fillHolidaysIndicesCall_holidaysFilledWithTheirYesterdayPrice(
        self, snapshot
    ):
        coin_and_usd_mapped_data = {
            datetime.date(2020, 3, 27): CoinAndUSDData(
                date=datetime.date(2020, 3, 27), free_usd=8090.0, nima_usd=None
            ),
            datetime.date(2020, 3, 24): CoinAndUSDData(
                date=datetime.date(2020, 3, 27), free_usd=8080.0, nima_usd=None
            ),
            datetime.date(2020, 3, 21): CoinAndUSDData(
                date=datetime.date(2020, 3, 27), free_usd=8040.0, nima_usd=None
            ),
            datetime.date(2020, 3, 28): CoinAndUSDData(
                date=datetime.date(2020, 3, 27), free_usd=8050.0, nima_usd=None
            ),
        }
        data_populator = CoinAndUSDDataPopulator()
        forward_filled_mapped_data = data_populator._forward_fill_missing_values(
            coin_and_usd_mapped_data
        )
        assert len(forward_filled_mapped_data) == 8
        assert forward_filled_mapped_data[datetime.date(2020, 3, 22)].free_usd == 8040.0
        assert forward_filled_mapped_data[datetime.date(2020, 3, 23)].free_usd == 8040.0
        assert forward_filled_mapped_data[datetime.date(2020, 3, 26)].free_usd == 8080.0

        assert datetime.date(2020, 3, 29) not in forward_filled_mapped_data.keys()
        assert datetime.date(2020, 3, 20) not in forward_filled_mapped_data.keys()
