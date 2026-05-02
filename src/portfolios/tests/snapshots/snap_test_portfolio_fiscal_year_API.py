# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestPortfolioFiscalYearAPI.test_portfolioWithFiscalYearExists_callCreateAPIByOverlappedDate_errorReturned 1'
] = ['Fiscal year overlaps with an existing fiscal year.']

snapshots[
    'TestPortfolioFiscalYearAPI.test_someFiscalYearsExistsForAPortfolio_destroyAPICalled_objectDestroyedSuccessfully 1'
] = b''

snapshots[
    'TestPortfolioFiscalYearAPI.test_someFiscalYearsExistsForAPortfolio_listAPICalled_allReturnedWithCorrectOrder 1'
] = [
    {'end_date': '2027-12-30', 'start_date': '2026-01-01'},
    {'end_date': '2024-12-30', 'start_date': '2024-01-01'},
    {'end_date': '2023-12-30', 'start_date': '2023-01-01'},
    {'end_date': '2022-12-30', 'start_date': '2022-01-01'},
    {'end_date': '2021-12-30', 'start_date': '2021-01-01'},
    {'end_date': '2020-12-30', 'start_date': '2020-01-01'},
    {'end_date': '1991-12-30', 'start_date': '1990-01-01'},
]
