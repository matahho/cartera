# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestTradeCommissionsAPI.test_listOfTradeCommissionsExists_listAPICalled_correctResponseReturned 1'
] = {
    'count': 6,
    'next': None,
    'previous': None,
    'results': [
        {
            'asset_type': 'stock',
            'start_date': '2019-01-01',
            'total_rate': '0.0037120000',
            'trade_market': 'bourse',
            'trade_type': 'buy',
        },
        {
            'asset_type': 'stock_right',
            'start_date': '2019-01-01',
            'total_rate': '0.0037120000',
            'trade_market': 'bourse',
            'trade_type': 'buy',
        },
        {
            'asset_type': 'stock',
            'start_date': '2019-01-01',
            'total_rate': '0.0088000000',
            'trade_market': 'bourse',
            'trade_type': 'sale',
        },
        {
            'asset_type': 'stock_right',
            'start_date': '2019-01-01',
            'total_rate': '0.0088000000',
            'trade_market': 'bourse',
            'trade_type': 'sale',
        },
        {
            'asset_type': 'underwrite',
            'start_date': '2019-01-01',
            'total_rate': '0.0029560000',
            'trade_market': 'bourse',
            'trade_type': 'buy',
        },
        {
            'asset_type': 'out_of_exchange_fund',
            'start_date': '2019-01-01',
            'total_rate': '0.0088000000',
            'trade_market': 'bourse',
            'trade_type': 'sale',
        },
    ],
    'total_pages': 1,
}

snapshots[
    'TestTradeCommissionsAPI.test_listOfTradeCommissionsExists_retrieveAPICalled_theProperTradeCommisionReturned 1'
] = {
    'IT_management_cap': 120000000,
    'IT_management_rate': '0.0001200000',
    'asset_type': 'stock',
    'bourse_retail_trades_cap': 300000000,
    'bourse_retail_trades_rate': '0.0002560000',
    'bourse_supervision_cap': 100000000,
    'bourse_supervision_rate': '0.0002400000',
    'brokers_cap': 300000000,
    'brokers_rate': '0.0030400000',
    'central_depository_cap': 240000000,
    'central_depository_rate': '0.0001440000',
    'start_date': '2019-01-01',
    'tax_rate': '0.0050000000',
    'trade_market': 'bourse',
    'trade_type': 'sale',
}
