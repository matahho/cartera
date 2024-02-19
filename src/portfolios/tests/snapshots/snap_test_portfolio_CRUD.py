# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestPortfolioAPI.test_getPortfolioList_noCondition_shouldPass 1'
] = b'[{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff","name":"porfto","statistics":null},{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd404","name":"porfto4","statistics":null},{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd403","name":"porfto3","statistics":null},{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd402","name":"porfto2","statistics":null},{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1","statistics":null},{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd400","name":"porfto0","statistics":{"aum":1000.0,"total_nav":1990.0,"twrr":null,"monthly_twrr":0.1,"annual_twrr":0.2,"daily_twrr":null,"daily_mwrr":null,"mwrr":null,"monthly_mwrr":null,"annual_mwrr":null,"balance":1000.0}}]'

snapshots[
    'TestPortfolioAPI.test_postPortfolio_createWithExistingName_errorReturned 1'
] = b'{"non_field_errors":["The fields name, portfolio_manager must make a unique set."]}'
