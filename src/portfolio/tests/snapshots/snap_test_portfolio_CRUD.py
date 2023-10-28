# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestPortfolioAPI.test_portfolioWithIndustryDistribtuionExists_callPortfolioDetailAPI_correctResponseReturned 1'
] = b'{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff","name":"porfto","security_distribution_by_industry":[{"industry_code":"1","value":100000,"industry_name":"\xd8\xb2\xd8\xb1\xd8\xa7\xd8\xb9\xd8\xaa \xd9\x88 \xd8\xae\xd8\xaf\xd9\x85\xd8\xa7\xd8\xaa \xd9\x88\xd8\xa7\xd8\xa8\xd8\xb3\xd8\xaa\xd9\x87"},{"industry_code":"14","value":100000,"industry_name":"\xd8\xa7\xd8\xb3\xd8\xaa\xd8\xae\xd8\xb1\xd8\xa7\xd8\xac \xd8\xb3\xd8\xa7\xdb\x8c\xd8\xb1 \xd9\x85\xd8\xb9\xd8\xa7\xd8\xaf\xd9\x86"}]}'

snapshots[
    'TestPortfolioAPI.test_portfolioWithoutIndustryDistribtuionExists_callPortfolioDetailAPI_correctResponseReturned 1'
] = b'{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff","name":"porfto","security_distribution_by_industry":[]}'

snapshots[
    'TestPortfolioAPI.test_postPortfolio_createWithExistingName_errorReturned 1'
] = b'{"non_field_errors":["The fields name, portfolio_manager must make a unique set."]}'
