# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestSecurityPerformanceAPI.test_portfolioNetZeroSecurityAggregationExists_listPortfolioPerformanceWithExcludeSold_emptyResponseReturned 1'
] = b'[]'

snapshots[
    'TestSecurityPerformanceAPI.test_portfolioNetZeroSecurityAggregationExists_listPortfolioPerformance_noErrorHappens 1'
] = b'[{"id":"an_id_is_here","name":"foo","symbol":"bar","total_volume":0,"performance":{"cost":0,"sold_volume":0,"value":0,"value_minus_commission":0.0,"cost_per_share":0,"today_profit":0.0,"break_even_price":0,"held_security_profit":0.0,"profit_from_held_securities_percentage":0,"sold_value_minus_commission":0,"profit_from_sold_securities":0,"sold_value":0,"total_profit":0.0,"average_sold_price":0,"sold_volume_since_start":2000,"sold_value_since_start":4000000,"sold_value_minus_commission_since_start":3964800,"average_sold_price_since_start":2000,"total_profit_since_start":0.0,"profit_from_sold_securities_minus_commission_since_start":0.0,"dps":0,"total_profit_percentage":0.0},"total_tradable_volume":0,"total_non_tradable_volume":0,"industry_code":"1","industry_name":"\xd8\xb2\xd8\xb1\xd8\xa7\xd8\xb9\xd8\xaa \xd9\x88 \xd8\xae\xd8\xaf\xd9\x85\xd8\xa7\xd8\xaa \xd9\x88\xd8\xa7\xd8\xa8\xd8\xb3\xd8\xaa\xd9\x87","is_stock_right":false,"security_type":"stock","close_price":2000,"yesterday_price":2000,"fund_type":null}]'

snapshots[
    'TestSecurityPerformanceAPI.test_portfolioWithActionsExist_listPortfolioPerformance_fundTypeReturnedCorrectly 1'
] = [
    {
        'close_price': 2000,
        'fund_type': 'fixed_income_fund',
        'id': '394',
        'industry_code': '90',
        'industry_name': 'فعاليت هاي هنري، سرگرمي و خلاقانه',
        'is_stock_right': False,
        'name': 'fund_sec',
        'performance': {
            'average_sold_price': 0,
            'average_sold_price_since_start': 0,
            'break_even_price': 2002,
            'cost': 4000000,
            'cost_per_share': 2000.0,
            'dps': 0,
            'held_security_profit': -4750.0,
            'profit_from_held_securities_percentage': -0.11875,
            'profit_from_sold_securities': 0.0,
            'profit_from_sold_securities_minus_commission_since_start': 0,
            'sold_value': 0,
            'sold_value_minus_commission': 0,
            'sold_value_minus_commission_since_start': 0,
            'sold_value_since_start': 0,
            'sold_volume': 0,
            'sold_volume_since_start': 0,
            'today_profit': 0.0,
            'total_profit': -4750.0,
            'total_profit_percentage': -0.11875,
            'total_profit_since_start': -4750.0,
            'value': 4000000,
            'value_minus_commission': 3995250.0,
        },
        'security_type': 'fund',
        'symbol': 'fund1',
        'total_non_tradable_volume': 0,
        'total_tradable_volume': 2000,
        'total_volume': 2000,
        'yesterday_price': 2000,
    }
]

snapshots[
    'TestSecurityPerformanceAPI.test_portfolioWithBuySaleCapitalRaiseActionsOfMultipleSecurities_listPortfolioPerformanceWithDate_allOK 1'
] = b'[{"id":"I_have_0_dogs","name":"security No.0","symbol":"sec-0","total_volume":2000,"performance":{"cost":4000000,"sold_volume":0,"value":4000000,"value_minus_commission":3964800.0,"cost_per_share":2000.0,"today_profit":0.0,"break_even_price":2018,"held_security_profit":-35200.0,"profit_from_held_securities_percentage":-0.88,"sold_value_minus_commission":0,"profit_from_sold_securities":0.0,"sold_value":0,"total_profit":-35200.0,"average_sold_price":0,"sold_volume_since_start":0,"sold_value_since_start":0,"sold_value_minus_commission_since_start":0,"average_sold_price_since_start":0,"total_profit_since_start":-35200.0,"profit_from_sold_securities_minus_commission_since_start":0,"dps":0,"total_profit_percentage":-0.88},"total_tradable_volume":2000,"total_non_tradable_volume":0,"industry_code":"1","industry_name":"\xd8\xb2\xd8\xb1\xd8\xa7\xd8\xb9\xd8\xaa \xd9\x88 \xd8\xae\xd8\xaf\xd9\x85\xd8\xa7\xd8\xaa \xd9\x88\xd8\xa7\xd8\xa8\xd8\xb3\xd8\xaa\xd9\x87","is_stock_right":false,"security_type":"stock","close_price":2000,"yesterday_price":2000,"fund_type":null}]'

snapshots[
    'TestSecurityPerformanceAPI.test_portfolioWithMultipleActionsOnMultipleSecurities_listPortfolioPerformanceByDate_correctClosePricedReturned 1'
] = b'[{"id":"I_have_0_dogs","name":"security No.0","symbol":"sec-0","total_volume":2000,"performance":{"cost":4000000,"sold_volume":0,"value":54000000,"value_minus_commission":53524800.0,"cost_per_share":2000.0,"today_profit":1982400.0,"break_even_price":2018,"held_security_profit":49524800.0,"profit_from_held_securities_percentage":1238.12,"sold_value_minus_commission":0,"profit_from_sold_securities":0.0,"sold_value":0,"total_profit":49524800.0,"average_sold_price":0,"sold_volume_since_start":0,"sold_value_since_start":0,"sold_value_minus_commission_since_start":0,"average_sold_price_since_start":0,"total_profit_since_start":49524800.0,"profit_from_sold_securities_minus_commission_since_start":0,"dps":0,"total_profit_percentage":1238.12},"total_tradable_volume":2000,"total_non_tradable_volume":0,"industry_code":"1","industry_name":"\xd8\xb2\xd8\xb1\xd8\xa7\xd8\xb9\xd8\xaa \xd9\x88 \xd8\xae\xd8\xaf\xd9\x85\xd8\xa7\xd8\xaa \xd9\x88\xd8\xa7\xd8\xa8\xd8\xb3\xd8\xaa\xd9\x87","is_stock_right":false,"security_type":"stock","close_price":27000,"yesterday_price":26000,"fund_type":null}]'
