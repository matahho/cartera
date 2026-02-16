# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestStatisticsPDFExporter.test_portfolioWithStatistics_tryToExportThemIntoPDF_exportedCorrectly 1'
] = [
    'value_of_securities_minus_commission',
    'broker_current_balance',
    'value_of_receivables',
    'other_debt',
    'brokerage_cash',
    'total_debt',
    'aum_minus_commission',
    'total_nav_minus_commission',
    'twrr',
    'mwrr',
    'gain',
    'annual_twrr',
    'annual_mwrr',
    'annual_gain',
    'monthly_twrr',
    'monthly_mwrr',
    'monthly_gain',
    'daily_twrr',
    'daily_mwrr',
    'daily_gain',
]
