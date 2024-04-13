# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestPortfolioCodalExportAPI.test_portfolioExists_exportAPICalledWithWrongUUID_errorReturned 1'
] = b'{"detail":"Not found."}'

snapshots[
    'TestPortfolioCodalExportAPI.test_portfolioWithDataExists_exportAPICalledWithNoStartOrEndDate_errorReturned 1'
] = b'["start_date query param is required"]'

snapshots[
    'TestPortfolioCodalExportAPI.test_portfolioWithDataExists_exportAPICalledWithNoStartOrEndDate_errorReturned 2'
] = b'["end_date query param is required"]'

snapshots[
    'TestPortfolioCodalExportAPI.test_portfolioWithDataExists_exportAPICalledWithNoStartOrEndDate_errorReturned 3'
] = b'["start_date query param is required"]'

snapshots[
    'TestPortfolioCodalExportAPI.test_portfolioWithDataExists_exportAPICalledWithNoStartOrEndDate_errorReturned 4'
] = b'["start_date query param is required"]'

snapshots[
    'TestPortfolioCodalExportAPI.test_portfolioWithDataExists_exportAPICalledWithNoStartOrEndDate_errorReturned 5'
] = b'["end_date query param is required"]'

snapshots[
    'TestPortfolioCodalExportAPI.test_userNotOwnerOfPortfolio_exportAPICalled_errorReturned 1'
] = b'{"detail":"You do not have permission to perform this action."}'

snapshots[
    'TestPortfolioCodalExporter.test_coreReturnNoneForASecurity_codalExporterCreated_correctDataCalculated 1'
] = [
    {
        'end_break_even_price': 1500.0,
        'end_capital': None,
        'end_cost': 30000000,
        'end_price': 100,
        'end_share_counts': 20000,
        'end_value': 2000000,
        'ownership_percentage': 0,
        'security_name': 'foo (bar)',
        'security_nominal_price': 1000,
        'start_cost': 15000000,
        'start_share_counts': 10000,
        'start_value': 1000000,
    }
]

snapshots[
    'TestPortfolioCodalExporter.test_portfolioWithOwnedSecuritiesExists_codalExporterCreated_correctDataCalculated 1'
] = [
    {
        'end_break_even_price': 1500.0,
        'end_capital': 1000000,
        'end_cost': 30000000,
        'end_price': 100,
        'end_share_counts': 20000,
        'end_value': 2000000,
        'ownership_percentage': 0.02,
        'security_name': 'foo (bar)',
        'security_nominal_price': 1000,
        'start_cost': 15000000,
        'start_share_counts': 10000,
        'start_value': 1000000,
    }
]
