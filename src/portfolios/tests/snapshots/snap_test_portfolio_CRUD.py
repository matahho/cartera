# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestPortfolioAPI.test_getLivePortfolioList_noCondition_shouldPass 1'
] = b'[{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd404","name":"porfto4","statistics":{"aum":0.0,"total_nav":0.0,"total_nav_minus_commission":0.0,"twrr":null,"monthly_twrr":null,"annual_twrr":null,"daily_twrr":null,"daily_mwrr":null,"mwrr":null,"monthly_mwrr":null,"annual_mwrr":null,"balance":null},"status":"active","bourse_code":"bourse_code4"},{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd403","name":"porfto3","statistics":{"aum":0.0,"total_nav":0.0,"total_nav_minus_commission":0.0,"twrr":null,"monthly_twrr":null,"annual_twrr":null,"daily_twrr":null,"daily_mwrr":null,"mwrr":null,"monthly_mwrr":null,"annual_mwrr":null,"balance":null},"status":"active","bourse_code":"bourse_code3"},{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd402","name":"porfto2","statistics":{"aum":0.0,"total_nav":0.0,"total_nav_minus_commission":0.0,"twrr":null,"monthly_twrr":null,"annual_twrr":null,"daily_twrr":null,"daily_mwrr":null,"mwrr":null,"monthly_mwrr":null,"annual_mwrr":null,"balance":null},"status":"active","bourse_code":"bourse_code2"},{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1","statistics":{"aum":0.0,"total_nav":0.0,"total_nav_minus_commission":0.0,"twrr":null,"monthly_twrr":null,"annual_twrr":null,"daily_twrr":null,"daily_mwrr":null,"mwrr":null,"monthly_mwrr":null,"annual_mwrr":null,"balance":null},"status":"active","bourse_code":"bourse_code1"},{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd400","name":"porfto0","statistics":{"aum":9000.0,"total_nav":9000.0,"total_nav_minus_commission":9000.0,"twrr":null,"monthly_twrr":null,"annual_twrr":null,"daily_twrr":null,"daily_mwrr":null,"mwrr":null,"monthly_mwrr":null,"annual_mwrr":null,"balance":null},"status":"active","bourse_code":"bourse_code0"}]'

snapshots[
    'TestPortfolioAPI.test_portfolioExists_updatePortfolioAPIWithNewStatusCalled_portfolioUpdatedCorrectly 1'
] = b'{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd400","name":"porfto0","statistics":{"aum":0.0,"total_nav":0.0,"total_nav_minus_commission":0.0,"twrr":null,"monthly_twrr":null,"annual_twrr":null,"daily_twrr":null,"daily_mwrr":null,"mwrr":null,"monthly_mwrr":null,"annual_mwrr":null,"balance":null},"status":"inactive","bourse_code":"bourse_code0"}'

snapshots[
    'TestPortfolioAPI.test_portfolioExists_updatePortfolioAPIWithNewStatusCalled_portfolioUpdatedCorrectly 2'
] = b'{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd400","name":"porfto0","statistics":{"aum":0.0,"total_nav":0.0,"total_nav_minus_commission":0.0,"twrr":null,"monthly_twrr":null,"annual_twrr":null,"daily_twrr":null,"daily_mwrr":null,"mwrr":null,"monthly_mwrr":null,"annual_mwrr":null,"balance":null},"status":"checkout_in_progress","bourse_code":"bourse_code0"}'

snapshots[
    'TestPortfolioAPI.test_portfolioExists_updatePortfolioGETAPICalledWithFilters_correctReponseReturned 1'
] = b'[{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd400","name":"porfto0","statistics":{"aum":0.0,"total_nav":0.0,"total_nav_minus_commission":0.0,"twrr":null,"monthly_twrr":null,"annual_twrr":null,"daily_twrr":null,"daily_mwrr":null,"mwrr":null,"monthly_mwrr":null,"annual_mwrr":null,"balance":null},"status":"inactive","bourse_code":"bourse_code0"}]'

snapshots[
    'TestPortfolioAPI.test_portfolioExists_updatePortfolioGETAPICalledWithFilters_correctReponseReturned 2'
] = b'[{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd400","name":"porfto0","statistics":{"aum":0.0,"total_nav":0.0,"total_nav_minus_commission":0.0,"twrr":null,"monthly_twrr":null,"annual_twrr":null,"daily_twrr":null,"daily_mwrr":null,"mwrr":null,"monthly_mwrr":null,"annual_mwrr":null,"balance":null},"status":"checkout_in_progress","bourse_code":"bourse_code0"}]'

snapshots[
    'TestPortfolioAPI.test_portfolioExists_updatePortfolioGETAPICalledWithFilters_correctReponseReturned 3'
] = b'[{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd404","name":"porfto4","statistics":{"aum":0.0,"total_nav":0.0,"total_nav_minus_commission":0.0,"twrr":null,"monthly_twrr":null,"annual_twrr":null,"daily_twrr":null,"daily_mwrr":null,"mwrr":null,"monthly_mwrr":null,"annual_mwrr":null,"balance":null},"status":"active","bourse_code":"bourse_code4"},{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd403","name":"porfto3","statistics":{"aum":0.0,"total_nav":0.0,"total_nav_minus_commission":0.0,"twrr":null,"monthly_twrr":null,"annual_twrr":null,"daily_twrr":null,"daily_mwrr":null,"mwrr":null,"monthly_mwrr":null,"annual_mwrr":null,"balance":null},"status":"active","bourse_code":"bourse_code3"},{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd402","name":"porfto2","statistics":{"aum":0.0,"total_nav":0.0,"total_nav_minus_commission":0.0,"twrr":null,"monthly_twrr":null,"annual_twrr":null,"daily_twrr":null,"daily_mwrr":null,"mwrr":null,"monthly_mwrr":null,"annual_mwrr":null,"balance":null},"status":"active","bourse_code":"bourse_code2"},{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1","statistics":{"aum":0.0,"total_nav":0.0,"total_nav_minus_commission":0.0,"twrr":null,"monthly_twrr":null,"annual_twrr":null,"daily_twrr":null,"daily_mwrr":null,"mwrr":null,"monthly_mwrr":null,"annual_mwrr":null,"balance":null},"status":"active","bourse_code":"bourse_code1"}]'

snapshots[
    'TestPortfolioAPI.test_postPortfolio_createWithExistingName_errorReturned 1'
] = b'{"non_field_errors":["The fields name, portfolio_manager must make a unique set."]}'
