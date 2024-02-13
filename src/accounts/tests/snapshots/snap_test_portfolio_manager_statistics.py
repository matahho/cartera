# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestPortfolioManagerStatisticsAPI.test_portfolioManagerWithMultiplePortfolioExists_portfolioManagerStatisticsAPICalled_correctResponseReturned 1'
] = b'{"portfolio_manager":null,"aum":null,"balance":null,"total_nav":null,"value_of_securities":null,"twrr":null,"daily_twrr":null,"monthly_twrr":null,"annual_twrr":null,"gain":null,"daily_gain":null,"monthly_gain":null,"annual_gain":null}'

snapshots[
    'TestPortfolioManagerStatisticsAPI.test_portfolioManagerWithZeroShareCountOfASecurityExists_statisticsAPICalled_listOfStatisticsReturned 1'
] = b'{"portfolio_manager":null,"aum":null,"balance":null,"total_nav":null,"value_of_securities":null,"twrr":null,"daily_twrr":null,"monthly_twrr":null,"annual_twrr":null,"gain":null,"daily_gain":null,"monthly_gain":null,"annual_gain":null}'
