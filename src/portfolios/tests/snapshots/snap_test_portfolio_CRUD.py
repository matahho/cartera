# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestPortfolioAPI.test_getPortfolioList_noCondition_shouldPass 1'
] = b'[{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd404","name":"porfto4","status":"active","bourse_code":"bourse_code4","portfolio_access":{"has_view_access":true,"has_edit_access":false}},{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd403","name":"porfto3","status":"active","bourse_code":"bourse_code3","portfolio_access":{"has_view_access":true,"has_edit_access":false}},{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd402","name":"porfto2","status":"active","bourse_code":"bourse_code2","portfolio_access":{"has_view_access":true,"has_edit_access":false}},{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1","status":"active","bourse_code":"bourse_code1","portfolio_access":{"has_view_access":true,"has_edit_access":false}},{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd400","name":"porfto0","status":"active","bourse_code":"bourse_code0","portfolio_access":{"has_view_access":true,"has_edit_access":false}}]'

snapshots[
    'TestPortfolioAPI.test_portfolioExists_updatePortfolioAPIWithNewStatusCalled_portfolioUpdatedCorrectly 1'
] = b'{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd400","name":"porfto0","status":"inactive","bourse_code":"bourse_code0","portfolio_access":{"has_view_access":true,"has_edit_access":true}}'

snapshots[
    'TestPortfolioAPI.test_portfolioExists_updatePortfolioAPIWithNewStatusCalled_portfolioUpdatedCorrectly 2'
] = b'{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd400","name":"porfto0","status":"checkout_in_progress","bourse_code":"bourse_code0","portfolio_access":{"has_view_access":true,"has_edit_access":true}}'

snapshots[
    'TestPortfolioAPI.test_portfolioExists_updatePortfolioGETAPICalledWithFilters_correctReponseReturned 1'
] = b'[{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd400","name":"porfto0","status":"inactive","bourse_code":"bourse_code0","portfolio_access":{"has_view_access":true,"has_edit_access":false}}]'

snapshots[
    'TestPortfolioAPI.test_portfolioExists_updatePortfolioGETAPICalledWithFilters_correctReponseReturned 2'
] = b'[{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd400","name":"porfto0","status":"checkout_in_progress","bourse_code":"bourse_code0","portfolio_access":{"has_view_access":true,"has_edit_access":false}}]'

snapshots[
    'TestPortfolioAPI.test_portfolioExists_updatePortfolioGETAPICalledWithFilters_correctReponseReturned 3'
] = b'[{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd404","name":"porfto4","status":"active","bourse_code":"bourse_code4","portfolio_access":{"has_view_access":true,"has_edit_access":false}},{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd403","name":"porfto3","status":"active","bourse_code":"bourse_code3","portfolio_access":{"has_view_access":true,"has_edit_access":false}},{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd402","name":"porfto2","status":"active","bourse_code":"bourse_code2","portfolio_access":{"has_view_access":true,"has_edit_access":false}},{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1","status":"active","bourse_code":"bourse_code1","portfolio_access":{"has_view_access":true,"has_edit_access":false}}]'

snapshots[
    'TestPortfolioAPI.test_postPortfolio_createWithExistingName_errorReturned 1'
] = b'{"non_field_errors":["Portfolio with this name already exists."]}'

snapshots[
    'TestPortfolioAPI.test_userWithNoEditPortfolioAccess_deleteAPICalled_errorReturned 1'
] = b'{"detail":"You do not have permission to perform this action."}'

snapshots[
    'TestPortfolioAPI.test_userWithNoEditPortfolioAccess_updateWithName_errorReturned 1'
] = b'{"detail":"You do not have permission to perform this action."}'

snapshots[
    'TestPortfolioWithStatisticsAPI.test_getPortfolioWithStatisticsList_noCondition_shouldPass 1'
] = b'[{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd404","name":"porfto4","status":"active","bourse_code":"bourse_code4","statistics":{"aum":0,"total_nav":0,"total_nav_minus_commission":0,"twrr":null,"monthly_twrr":null,"annual_twrr":null,"daily_twrr":null,"daily_mwrr":null,"mwrr":null,"monthly_mwrr":null,"annual_mwrr":null,"balance":0,"fiscal_year_twrr":null,"fiscal_year_mwrr":null,"fiscal_year_gain":null}},{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd403","name":"porfto3","status":"active","bourse_code":"bourse_code3","statistics":{"aum":0,"total_nav":0,"total_nav_minus_commission":0,"twrr":null,"monthly_twrr":null,"annual_twrr":null,"daily_twrr":null,"daily_mwrr":null,"mwrr":null,"monthly_mwrr":null,"annual_mwrr":null,"balance":0,"fiscal_year_twrr":null,"fiscal_year_mwrr":null,"fiscal_year_gain":null}},{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd402","name":"porfto2","status":"active","bourse_code":"bourse_code2","statistics":{"aum":0,"total_nav":0,"total_nav_minus_commission":0,"twrr":null,"monthly_twrr":null,"annual_twrr":null,"daily_twrr":null,"daily_mwrr":null,"mwrr":null,"monthly_mwrr":null,"annual_mwrr":null,"balance":0,"fiscal_year_twrr":null,"fiscal_year_mwrr":null,"fiscal_year_gain":null}},{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1","status":"active","bourse_code":"bourse_code1","statistics":{"aum":0,"total_nav":0,"total_nav_minus_commission":0,"twrr":null,"monthly_twrr":null,"annual_twrr":null,"daily_twrr":null,"daily_mwrr":null,"mwrr":null,"monthly_mwrr":null,"annual_mwrr":null,"balance":0,"fiscal_year_twrr":null,"fiscal_year_mwrr":null,"fiscal_year_gain":null}},{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd400","name":"porfto0","status":"active","bourse_code":"bourse_code0","statistics":{"aum":9000,"total_nav":9000,"total_nav_minus_commission":9000,"twrr":0.0,"monthly_twrr":null,"annual_twrr":null,"daily_twrr":null,"daily_mwrr":null,"mwrr":null,"monthly_mwrr":null,"annual_mwrr":null,"balance":9000.0,"fiscal_year_twrr":null,"fiscal_year_mwrr":null,"fiscal_year_gain":null}}]'
