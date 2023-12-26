# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestPortfolioManagerStatisticsAPI.test_portfolioManagerWithMultiplePortfolioExists_portfolioManagerStatisticsAPICalled_correctResponseReturned 1'
] = b'{"industry_distribution":[{"industry_code":"1","value":170000,"industry_name":"\xd8\xb2\xd8\xb1\xd8\xa7\xd8\xb9\xd8\xaa \xd9\x88 \xd8\xae\xd8\xaf\xd9\x85\xd8\xa7\xd8\xaa \xd9\x88\xd8\xa7\xd8\xa8\xd8\xb3\xd8\xaa\xd9\x87"},{"industry_code":"14","value":150000,"industry_name":"\xd8\xa7\xd8\xb3\xd8\xaa\xd8\xae\xd8\xb1\xd8\xa7\xd8\xac \xd8\xb3\xd8\xa7\xdb\x8c\xd8\xb1 \xd9\x85\xd8\xb9\xd8\xa7\xd8\xaf\xd9\x86"}],"security_distribution":[{"total_value":100000,"name":"sec1","id":"6985","symbol":"das"},{"total_value":100000,"name":"sec2","id":"6986","symbol":"dast"},{"total_value":70000,"name":"sec1","id":"6985","symbol":"das"},{"total_value":50000,"name":"sec2","id":"6986","symbol":"dast"}],"aum":206000.0,"balance":-4000.0,"total_nav":206000.0,"value_of_securities":320000}'
