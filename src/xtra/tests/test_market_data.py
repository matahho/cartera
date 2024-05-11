from xtra.market_data import (
    replace_market_indices_to_cache,
    get_market_indices_from_cache,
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
