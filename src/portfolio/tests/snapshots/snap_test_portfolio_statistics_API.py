# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestPortfolioStatisticsAPI.test_portfolioNotStatistics_listAPICalled_emptyResponseReturned 1'
] = b'[]'

snapshots[
    'TestPortfolioStatisticsAPI.test_portfolioWithSomeStatisticRecords_listAPICalled_listOfStatisticsReturned 1'
] = b'[{"date":"2023-01-01","units":100,"nav_per_unit":1000,"aum":1000,"return_rate":0.1},{"date":"2023-01-02","units":100,"nav_per_unit":1050,"aum":1050,"return_rate":0.15}]'

snapshots[
    'TestPortfolioStatisticsAPI.test_userIsNotManagerOfPortfolio_listAPICalled_permissionErrorReturned 1'
] = b'{"detail":"You do not have permission to perform this action."}'
