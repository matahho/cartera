# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestPortfolioAUMSummaryAPIView.test_differentDataForTargetDateUSDAndPrevDateUSDExists_AUMSummaryAPICalled_AUMSummaryReturnedCorrectly 1'
] = b'{"aum":500000.0,"aum_changes":498010.0,"aum_changes_percentage":25025.628140703517,"free_usd_aum":4166.666666666667,"free_usd_aum_changes":4146.766666666667,"free_usd_aum_changes_percentage":20838.023450586268,"nima_usd_aum":4545.454545454545,"nima_usd_aum_changes":4523.343434343434,"nima_usd_aum_changes_percentage":20457.332115121055}'

snapshots[
    'TestPortfolioAUMSummaryAPIView.test_portfolioHasASecurityWithNullIndustry_AUMSummaryAPICalled_noErrorReturned 1'
] = b'{"aum":750000.0,"aum_changes":748010.0,"aum_changes_percentage":37588.44221105528,"free_usd_aum":6250.0,"free_usd_aum_changes":6233.416666666667,"free_usd_aum_changes_percentage":37588.442211055284,"nima_usd_aum":6818.181818181818,"nima_usd_aum_changes":6800.090909090909,"nima_usd_aum_changes_percentage":37588.442211055284}'

snapshots[
    'TestPortfolioAUMSummaryAPIView.test_portfolioWithDataExists_AUMSummaryAPICalledWithTargetDate_correctDataReturned 1'
] = b'{"aum":500000.0,"aum_changes":498010.0,"aum_changes_percentage":25025.628140703517,"free_usd_aum":null,"free_usd_aum_changes":null,"free_usd_aum_changes_percentage":null,"nima_usd_aum":null,"nima_usd_aum_changes":null,"nima_usd_aum_changes_percentage":null}'

snapshots[
    'TestPortfolioAUMSummaryAPIView.test_portfolioWithTheAUM_APICalled_AUMSummaryReturned 1'
] = b'{"aum":500000.0,"aum_changes":498010.0,"aum_changes_percentage":25025.628140703517,"free_usd_aum":4166.666666666667,"free_usd_aum_changes":4150.083333333334,"free_usd_aum_changes_percentage":25025.628140703524,"nima_usd_aum":4545.454545454545,"nima_usd_aum_changes":4527.363636363636,"nima_usd_aum_changes_percentage":25025.628140703517}'

snapshots[
    'TestPortfolioAUMSummaryAPIView.test_userDoesNotHaveAccessToPortfolio_AUMSummaryAPICalled_permissionErrorReturned 1'
] = b'{"detail":"Not found."}'
