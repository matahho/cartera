# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestStatisticsPDFExporter.test_portfolioWithStatistics_tryToExportThemIntoPDF_exportedCorrectly 1'
] = [
    'units',
    'aum',
    'aum_minus_commission',
    'daily_twrr',
    'monthly_twrr',
    'annual_twrr',
    'monthly_mwrr',
    'annual_mwrr',
    'daily_mwrr',
    'mwrr',
    'twrr',
    'total_nav',
    'total_nav_minus_commission',
    'value_of_securities',
    'value_of_securities_minus_commission',
    'gain',
    'daily_gain',
    'monthly_gain',
    'annual_gain',
    'value_of_receivables',
    'average_capital',
    'fiscal_year_gain',
    'fiscal_year_twrr',
    'fiscal_year_mwrr',
]
