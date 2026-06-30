import datetime
import pytest
from django.utils import timezone

from xtra.market_data_cache_service import (
    AllMarketIndicesData,
    MarketIndicesDataPopulator,
)


@pytest.mark.django_db()
class TestFullMarketDataCacheService:
    def test_unsortedAllMarketDataArrive_convertToMappedDataIsCalled_mappedDataIsReturned(
        self, snapshot
    ):
        full_market_data_api_response = [
            {
                'report_date': '2008-12-08',
                'overall_index': 9089,
                'equal_weighted_index': None,
                'free_float_indicator': None,
                'no_duplicate_indicator': None,
                'enigma_indicator': None,
            },
            {
                'report_date': '2008-12-10',
                'overall_index': 9023,
                'equal_weighted_index': None,
                'free_float_indicator': None,
                'no_duplicate_indicator': None,
                'enigma_indicator': None,
            },
            {
                'report_date': '2008-12-13',
                'overall_index': 8973,
                'equal_weighted_index': None,
                'free_float_indicator': None,
                'no_duplicate_indicator': None,
                'enigma_indicator': None,
            },
            {
                'report_date': '2008-12-14',
                'overall_index': 8907,
                'equal_weighted_index': None,
                'free_float_indicator': None,
                'no_duplicate_indicator': None,
                'enigma_indicator': None,
            },
        ]
        data_populator = MarketIndicesDataPopulator()
        mapped_data = data_populator._get_mapped_data_from_api_response(
            full_market_data_api_response
        )
        snapshot.assert_match(mapped_data)

    def test_mappedFullMarketDataArriveWithEmptyHolidays_fillHolidaysIndicesCall_holidaysFilledWithTheirYesterdayPrice(
        self, snapshot
    ):
        mapped_data = {
            datetime.date(2008, 12, 8): AllMarketIndicesData(
                date=datetime.date(2008, 12, 8),
                overall_index=9089,
                equal_weighted_index=None,
                free_float_indicator=None,
                no_duplicate_indicator=None,
                enigma_indicator=None,
            ),
            datetime.date(2008, 12, 10): AllMarketIndicesData(
                date=datetime.date(2008, 12, 10),
                overall_index=9023,
                equal_weighted_index=None,
                free_float_indicator=None,
                no_duplicate_indicator=None,
                enigma_indicator=None,
            ),
            datetime.date(2008, 12, 13): AllMarketIndicesData(
                date=datetime.date(2008, 12, 13),
                overall_index=8973,
                equal_weighted_index=None,
                free_float_indicator=None,
                no_duplicate_indicator=None,
                enigma_indicator=None,
            ),
            datetime.date(2008, 12, 14): AllMarketIndicesData(
                date=datetime.date(2008, 12, 14),
                overall_index=8907,
                equal_weighted_index=None,
                free_float_indicator=None,
                no_duplicate_indicator=None,
                enigma_indicator=None,
            ),
        }
        data_populator = MarketIndicesDataPopulator()
        forward_filled_mapped_data = data_populator._forward_fill_missing_values(
            mapped_data
        )
        assert len(forward_filled_mapped_data) == (
            (timezone.now().date() - datetime.date(2008, 12, 8)).days + 1
        )
        assert (
            forward_filled_mapped_data[datetime.date(2008, 12, 9)].overall_index == 9089
        )
        assert (
            forward_filled_mapped_data[datetime.date(2008, 12, 11)].overall_index
            == 9023
        )
        assert (
            forward_filled_mapped_data[datetime.date(2008, 12, 12)].overall_index
            == 9023
        )

        assert datetime.date(2008, 12, 7) not in forward_filled_mapped_data.keys()
