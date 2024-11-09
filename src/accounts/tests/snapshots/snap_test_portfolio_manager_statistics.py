# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestPortfolioManagerStatisticsAPI.test_portfolioManagerExists_portfolioManagerStatisticsAPICalledWithTargetDate_correctResponseReturned 1'
] = {
    'annual_gain': None,
    'annual_twrr': None,
    'aum': 121000,
    'aum_minus_commission': 119944,
    'balance': 1000,
    'daily_gain': None,
    'daily_twrr': None,
    'gain': 0.0,
    'industry_distribution': [
        {'industry_code': '14', 'industry_name': 'استخراج سایر معادن', 'value': 1200000}
    ],
    'monthly_gain': None,
    'monthly_twrr': None,
    'security_distribution': [
        {'id': '6986', 'name': 'sec2', 'symbol': 'dast', 'total_value': 1200000}
    ],
    'security_type_distribution': [{'security_type': 'stock', 'total_value': 1200000}],
    'total_nav': 121000,
    'total_nav_minus_commission': 119944,
    'twrr': 0.0,
    'value_of_receivables': 0,
    'value_of_securities': 120000,
    'value_of_securities_minus_commission': 118944,
}

snapshots[
    'TestPortfolioManagerStatisticsAPI.test_portfolioManagerWithMultiplePortfolioExists_portfolioManagerStatisticsAPICalled_correctResponseReturned 1'
] = b'{"industry_distribution":[{"industry_code":"1","value":1700000,"industry_name":"\xd8\xb2\xd8\xb1\xd8\xa7\xd8\xb9\xd8\xaa \xd9\x88 \xd8\xae\xd8\xaf\xd9\x85\xd8\xa7\xd8\xaa \xd9\x88\xd8\xa7\xd8\xa8\xd8\xb3\xd8\xaa\xd9\x87"},{"industry_code":"14","value":1500000,"industry_name":"\xd8\xa7\xd8\xb3\xd8\xaa\xd8\xae\xd8\xb1\xd8\xa7\xd8\xac \xd8\xb3\xd8\xa7\xdb\x8c\xd8\xb1 \xd9\x85\xd8\xb9\xd8\xa7\xd8\xaf\xd9\x86"}],"security_distribution":[{"total_value":1700000,"name":"sec1","symbol":"das","id":"6985"},{"total_value":1500000,"name":"sec2","symbol":"dast","id":"6986"}],"security_type_distribution":[{"security_type":"stock","total_value":3200000}],"aum":320000,"aum_minus_commission":317184,"balance":-4000,"total_nav":316000,"total_nav_minus_commission":313184,"value_of_securities":320000,"value_of_securities_minus_commission":317184,"twrr":-0.01571417795992258,"daily_twrr":0.0,"monthly_twrr":0.0,"annual_twrr":0.0,"gain":-5000.0,"daily_gain":0.0,"monthly_gain":0.0,"annual_gain":0.0,"value_of_receivables":0}'

snapshots[
    'TestPortfolioManagerStatisticsAPI.test_portfolioManagerWithOptionAndStockExists_statisticsAPICalled_commissionAppliedOnlyOnStocksNotDerivatives 1'
] = b'{"industry_distribution":[{"industry_code":"1","value":4600000,"industry_name":"\xd8\xb2\xd8\xb1\xd8\xa7\xd8\xb9\xd8\xaa \xd9\x88 \xd8\xae\xd8\xaf\xd9\x85\xd8\xa7\xd8\xaa \xd9\x88\xd8\xa7\xd8\xa8\xd8\xb3\xd8\xaa\xd9\x87"}],"security_distribution":[{"total_value":4000000,"name":"foo","symbol":"bar","id":"an_id_is_here"},{"total_value":600000,"name":"pullout-stock","symbol":"\xd8\xb6unluck","id":"9029"}],"security_type_distribution":[{"security_type":"stock","total_value":4000000},{"security_type":"option","total_value":600000}],"aum":1000000,"aum_minus_commission":996480,"balance":-1000000,"total_nav":0,"total_nav_minus_commission":-3520,"value_of_securities":1000000,"value_of_securities_minus_commission":996480,"twrr":0.0,"daily_twrr":0.0,"monthly_twrr":0.0,"annual_twrr":0.0,"gain":0.0,"daily_gain":0.0,"monthly_gain":0.0,"annual_gain":0.0,"value_of_receivables":0}'

snapshots[
    'TestPortfolioManagerStatisticsAPI.test_portfolioManagerWithPrefrenseces_statisticsAPICalled_commissionAppliedOnlyOnStocksNotDerivatives 1'
] = b'{"industry_distribution":[{"industry_code":"1","value":4600000,"industry_name":"\xd8\xb2\xd8\xb1\xd8\xa7\xd8\xb9\xd8\xaa \xd9\x88 \xd8\xae\xd8\xaf\xd9\x85\xd8\xa7\xd8\xaa \xd9\x88\xd8\xa7\xd8\xa8\xd8\xb3\xd8\xaa\xd9\x87"}],"security_distribution":[{"total_value":4000000,"name":"foo","symbol":"bar","id":"an_id_is_here"},{"total_value":600000,"name":"pullout-stock","symbol":"\xd8\xb6unluck","id":"9029"}],"security_type_distribution":[{"security_type":"stock","total_value":4000000},{"security_type":"option","total_value":600000}],"aum":1000000,"aum_minus_commission":996480,"balance":-1000000,"total_nav":0,"total_nav_minus_commission":-3520,"value_of_securities":1000000,"value_of_securities_minus_commission":996480,"twrr":0.0,"daily_twrr":0.0,"monthly_twrr":0.0,"annual_twrr":0.0,"gain":0.0,"daily_gain":0.0,"monthly_gain":0.0,"annual_gain":0.0,"value_of_receivables":0}'

snapshots[
    'TestPortfolioManagerStatisticsAPI.test_portfolioManagerWithZeroShareCountOfASecurityExists_statisticsAPICalled_listOfStatisticsReturned 1'
] = b'{"industry_distribution":[],"security_distribution":[],"security_type_distribution":[],"aum":0,"aum_minus_commission":0,"balance":0,"total_nav":0,"total_nav_minus_commission":0,"value_of_securities":0,"value_of_securities_minus_commission":0,"twrr":-1.0,"daily_twrr":null,"monthly_twrr":null,"annual_twrr":null,"gain":176.0,"daily_gain":0.0,"monthly_gain":0.0,"annual_gain":0.0,"value_of_receivables":0}'
