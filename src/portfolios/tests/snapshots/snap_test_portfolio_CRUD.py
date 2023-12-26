# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestPortfolioAPI.test_getPortfolioList_noCondition_shouldPass 1'
] = b'[{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff","name":"porfto","statistics":null},{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd404","name":"porfto4","statistics":null},{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd403","name":"porfto3","statistics":null},{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd402","name":"porfto2","statistics":null},{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1","statistics":null},{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd400","name":"porfto0","statistics":{"aum":1000.0,"total_nav":1990.0,"monthly_twrr":0.1,"annual_twrr":0.2,"daily_twrr":null,"balance":1000.0}}]'

snapshots[
    'TestPortfolioAPI.test_portfolioWithIndustryDistribtuionExists_callPortfolioDetailAPI_correctResponseReturned 1'
] = b'{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff","name":"porfto","industry_distribution":[{"industry_code":"1","value":100000,"industry_name":"\xd8\xb2\xd8\xb1\xd8\xa7\xd8\xb9\xd8\xaa \xd9\x88 \xd8\xae\xd8\xaf\xd9\x85\xd8\xa7\xd8\xaa \xd9\x88\xd8\xa7\xd8\xa8\xd8\xb3\xd8\xaa\xd9\x87"},{"industry_code":"14","value":100000,"industry_name":"\xd8\xa7\xd8\xb3\xd8\xaa\xd8\xae\xd8\xb1\xd8\xa7\xd8\xac \xd8\xb3\xd8\xa7\xdb\x8c\xd8\xb1 \xd9\x85\xd8\xb9\xd8\xa7\xd8\xaf\xd9\x86"}],"security_distribution":[{"total_value":100000,"name":"sec1","id":"6985","symbol":"das"},{"total_value":100000,"name":"sec2","id":"6986","symbol":"dast"}]}'

snapshots[
    'TestPortfolioAPI.test_portfolioWithoutIndustryDistribtuionExists_callPortfolioDetailAPI_correctResponseReturned 1'
] = b'{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff","name":"porfto","industry_distribution":[],"security_distribution":[]}'

snapshots[
    'TestPortfolioAPI.test_postPortfolio_createWithExistingName_errorReturned 1'
] = b'{"non_field_errors":["The fields name, portfolio_manager must make a unique set."]}'
