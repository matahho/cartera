from xtra.market_data import (
    replace_market_indices_to_cache,
    get_market_indices_from_cache,
    fill_missing_days_market_indices,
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
            assert market_data[index]['report_date'] == cached_market_data[index].date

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
