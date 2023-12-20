# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestPortfolioStatisticsAPI.test_portfolioNotStatistics_listAPICalled_emptyResponseReturned 1'
] = b'{"date":null,"units":null,"nav_per_unit":null,"aum":null,"return_rate":null,"security_distribution":[]}'

snapshots[
    'TestPortfolioStatisticsAPI.test_portfolioWithSomeStatisticRecords_listAPICalled_listOfStatisticsReturned 1'
] = b'{"date":"2023-01-02","units":100,"nav_per_unit":1050.0,"aum":1050.0,"return_rate":0.15,"industry_distribution":[{"industry_code":"1","value":100000,"industry_name":"\xd8\xb2\xd8\xb1\xd8\xa7\xd8\xb9\xd8\xaa \xd9\x88 \xd8\xae\xd8\xaf\xd9\x85\xd8\xa7\xd8\xaa \xd9\x88\xd8\xa7\xd8\xa8\xd8\xb3\xd8\xaa\xd9\x87"},{"industry_code":"14","value":100000,"industry_name":"\xd8\xa7\xd8\xb3\xd8\xaa\xd8\xae\xd8\xb1\xd8\xa7\xd8\xac \xd8\xb3\xd8\xa7\xdb\x8c\xd8\xb1 \xd9\x85\xd8\xb9\xd8\xa7\xd8\xaf\xd9\x86"}],"security_distribution":[{"total_value":100000,"name":"sec1","id":"6985","symbol":"das"},{"total_value":100000,"name":"sec2","id":"6986","symbol":"dast"}]}'

snapshots[
    'TestPortfolioStatisticsAPI.test_userIsNotManagerOfPortfolio_listAPICalled_permissionErrorReturned 1'
] = b'{"detail":"You do not have permission to perform this action."}'
