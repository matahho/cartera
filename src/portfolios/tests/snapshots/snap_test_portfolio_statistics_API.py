# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestPortfolioStatisticsAPI.test_portfolioWithSomeStatisticRecords_listAPICalled_listOfStatisticsReturned 1'
] = b'{"units":null,"nav_per_unit":null,"aum":null,"daily_twrr":null,"monthly_twrr":null,"annual_twrr":null,"monthly_mwrr":null,"annual_mwrr":null,"mwrr":null,"twrr":null,"total_nav":null,"value_of_securities":null,"gain":null,"daily_gain":null,"monthly_gain":null,"annual_gain":null}'

snapshots[
    'TestPortfolioStatisticsAPI.test_portfolioWithZeroShareCountOfASecurityExists_statisticsAPICalled_listOfStatisticsReturned 1'
] = b'{"units":null,"nav_per_unit":null,"aum":null,"daily_twrr":null,"monthly_twrr":null,"annual_twrr":null,"monthly_mwrr":null,"annual_mwrr":null,"mwrr":null,"twrr":null,"total_nav":null,"value_of_securities":null,"gain":null,"daily_gain":null,"monthly_gain":null,"annual_gain":null}'

snapshots[
    'TestPortfolioStatisticsAPI.test_userIsNotManagerOfPortfolio_listAPICalled_permissionErrorReturned 1'
] = b'{"detail":"You do not have permission to perform this action."}'
