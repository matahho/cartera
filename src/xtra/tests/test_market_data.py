import datetime
from unittest import mock
from django.conf import settings
import pytest

from xtra.market_data import (
    replace_market_indices_to_cache,
    get_market_indices_from_cache,
    fill_missing_days_market_indices,
    get_market_index_return_for_a_day,
    get_market_data,
)


class TestMarketData:
    def test_unsortedMarketIndicesArrive_marketDataHaveBeenPushedToRedis_itsSortedBasedOnDate(
        self,
    ):
        market_data = [
            {'report_date': '2023-01-02', 'overall_index': 1000000},
            {'report_date': '2023-01-05', 'overall_index': 1200000},
            {'report_date': '2023-01-04', 'overall_index': 1400000},
            {'report_date': '2023-01-03', 'overall_index': 1600000},
            {'report_date': '2023-01-01', 'overall_index': 1800000},
        ]
        replace_market_indices_to_cache(market_data)
        market_data.sort(key=lambda x: x['report_date'])
        cached_market_data = get_market_indices_from_cache()
        for index in range(len(market_data)):
            assert (
                datetime.datetime.strptime(
                    market_data[index]['report_date'], settings.DATE_STR_FORMAT
                ).date()
                == cached_market_data[index].date
            )

    def test_sortedMarketIndicesArriveWithEmptyHolidays_fillHolidaysIndicexCall_HolidaysFilledWithTheirYesterdayPrice(
        self,
    ):
        market_data = [
            {'report_date': '2023-01-01', 'overall_index': 1000000},
            {'report_date': '2023-01-04', 'overall_index': 1600000},
            {'report_date': '2023-01-05', 'overall_index': 1800000},
            {'report_date': '2023-01-08', 'overall_index': 1900000},
        ]

        fill_missing_days_market_indices(market_data)
        assert len(market_data) == 8
        assert market_data[1]['report_date'] == '2023-01-02'
        assert market_data[2]['report_date'] == '2023-01-03'
        assert market_data[1]['overall_index'] == market_data[0]['overall_index']
        assert market_data[2]['overall_index'] == market_data[0]['overall_index']

        assert market_data[5]['report_date'] == '2023-01-06'
        assert market_data[6]['report_date'] == '2023-01-07'
        assert market_data[5]['overall_index'] == market_data[4]['overall_index']
        assert market_data[6]['overall_index'] == market_data[4]['overall_index']

    @mock.patch('xtra.market_data.get_market_data', get_market_indices_from_cache)
    def test_MarketIndexExist_getMarketIndexRequestWithOlderTargetDateThanLastMarketIndex_fillUntilLastMarketIndex(
        self,
    ):
        market_data = [
            {'report_date': '2023-01-01', 'overall_index': 1000000},
            {'report_date': '2023-01-02', 'overall_index': 1200000},
            {'report_date': '2023-01-03', 'overall_index': 1400000},
            {'report_date': '2023-01-04', 'overall_index': 1600000},
            {'report_date': '2023-01-05', 'overall_index': 1800000},
        ]
        start_date = datetime.date(2023, 1, 2)
        target_date = datetime.date(2023, 1, 7)

        replace_market_indices_to_cache(market_data)
        assert (
            get_market_index_return_for_a_day(start_date, target_date)
            == (1800000 - 1200000) / 1800000
        )

    @mock.patch('xtra.market_data.get_market_data', get_market_indices_from_cache)
    def test_MarketIndexExist_getMarketIndexRequestWithSmallerStartDateThanFirstMarketIndex_fillUntilStartDate(
        self,
    ):
        market_data = [
            {'report_date': '2023-01-03', 'overall_index': 1000000},
            {'report_date': '2023-01-04', 'overall_index': 1200000},
            {'report_date': '2023-01-05', 'overall_index': 1400000},
            {'report_date': '2023-01-06', 'overall_index': 1600000},
            {'report_date': '2023-01-07', 'overall_index': 1800000},
        ]
        start_date = datetime.date(2023, 1, 1)
        target_date = datetime.date(2023, 1, 5)

        replace_market_indices_to_cache(market_data)
        assert get_market_index_return_for_a_day(start_date, target_date) is None

    @mock.patch('xtra.market_data.get_market_data', get_market_indices_from_cache)
    def test_MarketIndexExist_getMarketIndexRequestWithOlderStartDateThanLastMarketIndex_fillUntilTargetDate(
        self,
    ):
        market_data = [
            {'report_date': '2023-01-03', 'overall_index': 1000000},
            {'report_date': '2023-01-04', 'overall_index': 1200000},
            {'report_date': '2023-01-05', 'overall_index': 1400000},
            {'report_date': '2023-01-06', 'overall_index': 1600000},
            {'report_date': '2023-01-07', 'overall_index': 1800000},
        ]
        start_date = datetime.date(2040, 1, 1)
        target_date = datetime.date(2040, 1, 5)

        replace_market_indices_to_cache(market_data)
        assert get_market_index_return_for_a_day(start_date, target_date) == 0

    @mock.patch('xtra.market_data.get_market_data', get_market_indices_from_cache)
    def test_MarketIndexExist_startDateAndTargetDateNotExist_noneIsReturned(
        self,
    ):
        market_data = [
            {'report_date': '2023-01-03', 'overall_index': 1000000},
            {'report_date': '2023-01-04', 'overall_index': 1200000},
            {'report_date': '2023-01-05', 'overall_index': 1400000},
            {'report_date': '2023-01-06', 'overall_index': 1600000},
            {'report_date': '2023-01-07', 'overall_index': 1800000},
        ]
        start_date = datetime.date(2022, 12, 20)
        target_date = datetime.date(2022, 12, 25)

        replace_market_indices_to_cache(market_data)
        assert get_market_index_return_for_a_day(start_date, target_date) is None

    @mock.patch('xtra.market_data.get_market_data', get_market_indices_from_cache)
    def test_requestTOGetMarketIndexForADateRecieved_startDateDoesNotExist_marketIndexIsNone(
        self,
    ):
        market_data = [
            {'report_date': '2023-01-03', 'overall_index': 1000000},
            {'report_date': '2023-01-04', 'overall_index': 1200000},
            {'report_date': '2023-01-05', 'overall_index': 1400000},
            {'report_date': '2023-01-06', 'overall_index': 1600000},
            {'report_date': '2023-01-07', 'overall_index': 1800000},
        ]
        start_date = datetime.date(2022, 12, 20)
        target_date = datetime.date(2023, 1, 4)

        replace_market_indices_to_cache(market_data)
        assert get_market_index_return_for_a_day(start_date, target_date) is None

    @mock.patch('xtra.market_data.get_market_data', get_market_indices_from_cache)
    def test_requestTOGetMarketIndexForADateRecieved_targetDateDoesNotExist_marketIndexIsNone(
        self,
    ):
        market_data = [
            {'report_date': '2023-01-03', 'overall_index': 1000000},
            {'report_date': '2023-01-04', 'overall_index': 1200000},
            {'report_date': '2023-01-05', 'overall_index': 1400000},
            {'report_date': '2023-01-06', 'overall_index': 1600000},
            {'report_date': '2023-01-07', 'overall_index': 1800000},
        ]
        start_date = datetime.date(2023, 1, 5)
        target_date = datetime.date(2020, 1, 1)

        replace_market_indices_to_cache(market_data)
        assert get_market_index_return_for_a_day(start_date, target_date) is None

    @pytest.mark.django_db()
    @mock.patch('time.time')
    def test_marketIndexExistsInTTLCache_tryToRetrieveData_cacheHitedAndMissedCorrectly(
        self, mocked_time
    ):
        mocked_time.return_value = 1_723_378_825
        market_data = get_market_data()

        assert market_data == get_market_data()

        mocked_time.return_value = 1_723_378_825 + (3600 * 12)
        assert market_data != get_market_data()
