# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestSecurityPerformanceAPI.test_portfolioNetZeroSecurityAggregationExists_listPortfolioPerformance_noErrorHappens 1'
] = b'[{"id":"an_id_is_here","name":"foo","symbol":"bar","last_price":null,"close_price":null,"total_volume":0,"performance":{"cost":0.0,"sold_volume":0,"value":0,"value_minus_commission":0.0,"cost_per_share":0,"today_profit":0.0,"break_even_price":0.0,"held_security_profit":0.0,"profit_from_held_securities_percentage":0,"sold_value_minus_commission":0.0,"profit_from_sold_securities":0.0},"total_tradable_volume":0,"total_non_tradable_volume":0,"industry_code":"1","industry_name":"\xd8\xb2\xd8\xb1\xd8\xa7\xd8\xb9\xd8\xaa \xd9\x88 \xd8\xae\xd8\xaf\xd9\x85\xd8\xa7\xd8\xaa \xd9\x88\xd8\xa7\xd8\xa8\xd8\xb3\xd8\xaa\xd9\x87","is_stock_right":false,"yesterday_price":1999}]'

snapshots[
    'TestSecurityPerformanceAPI.test_portfolioWithBuySaleCapitalRaiseActionsOfMultipleSecurities_RetrievePortfolioPerformance_allOK 1'
] = b'{"id":"I_have_0_dogs","name":"security No.0","symbol":"sec-0","last_price":null,"close_price":null,"total_volume":4000,"performance":{"cost":6000000.0,"sold_volume":2000,"value":8000000,"value_minus_commission":7929600.0,"cost_per_share":1500.0,"today_profit":3964.7999999999997,"break_even_price":1513.317191283293,"held_security_profit":1929600.0,"profit_from_held_securities_percentage":32.16,"sold_value_minus_commission":1784160.0,"profit_from_sold_securities":-1215840.0},"total_tradable_volume":2000,"total_non_tradable_volume":2000,"industry_code":"1","industry_name":"\xd8\xb2\xd8\xb1\xd8\xa7\xd8\xb9\xd8\xaa \xd9\x88 \xd8\xae\xd8\xaf\xd9\x85\xd8\xa7\xd8\xaa \xd9\x88\xd8\xa7\xd8\xa8\xd8\xb3\xd8\xaa\xd9\x87","is_stock_right":false,"yesterday_price":1999}'

snapshots[
    'TestSecurityPerformanceAPI.test_portfolioWithBuySaleCapitalRaiseActionsOfMultipleSecurities_listPortfolioPerformance_allOK 1'
] = [
    {
        'close_price': None,
        'id': 'I_have_0_dogs',
        'industry_code': '1',
        'industry_name': 'زراعت و خدمات وابسته',
        'is_stock_right': False,
        'last_price': None,
        'name': 'security No.0',
        'performance': {
            'break_even_price': 1513.317191283293,
            'cost': 6000000.0,
            'cost_per_share': 1500.0,
            'held_security_profit': 1929600.0,
            'profit_from_held_securities_percentage': 32.16,
            'profit_from_sold_securities': -1215840.0,
            'sold_value_minus_commission': 1784160.0,
            'sold_volume': 2000,
            'today_profit': 3964.7999999999997,
            'value': 8000000,
            'value_minus_commission': 7929600.0,
        },
        'symbol': 'sec-0',
        'total_non_tradable_volume': 2000,
        'total_tradable_volume': 2000,
        'total_volume': 4000,
        'yesterday_price': 1999,
    },
    {
        'close_price': None,
        'id': 'I_have_1_dogs',
        'industry_code': '1',
        'industry_name': 'زراعت و خدمات وابسته',
        'is_stock_right': False,
        'last_price': None,
        'name': 'security No.1',
        'performance': {
            'break_even_price': 1008.8781275221953,
            'cost': 4000000.0,
            'cost_per_share': 1000.0,
            'held_security_profit': 3929600.0,
            'profit_from_held_securities_percentage': 98.24000000000001,
            'profit_from_sold_securities': 0.0,
            'sold_value_minus_commission': 0.0,
            'sold_volume': 0,
            'today_profit': 3964.7999999999997,
            'value': 8000000,
            'value_minus_commission': 7929600.0,
        },
        'symbol': 'sec-1',
        'total_non_tradable_volume': 2000,
        'total_tradable_volume': 2000,
        'total_volume': 4000,
        'yesterday_price': 1999,
    },
    {
        'close_price': None,
        'id': 'I_have_2_dogs',
        'industry_code': '1',
        'industry_name': 'زراعت و خدمات وابسته',
        'is_stock_right': False,
        'last_price': None,
        'name': 'security No.2',
        'performance': {
            'break_even_price': 2017.7562550443906,
            'cost': 4000000.0,
            'cost_per_share': 2000.0,
            'held_security_profit': -35200.0,
            'profit_from_held_securities_percentage': -0.88,
            'profit_from_sold_securities': 0.0,
            'sold_value_minus_commission': 0.0,
            'sold_volume': 0,
            'today_profit': 1982.3999999999999,
            'value': 4000000,
            'value_minus_commission': 3964800.0,
        },
        'symbol': 'sec-2',
        'total_non_tradable_volume': 0,
        'total_tradable_volume': 2000,
        'total_volume': 2000,
        'yesterday_price': 1999,
    },
]
