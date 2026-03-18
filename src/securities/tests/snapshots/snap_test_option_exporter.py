# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestOptionExcelExporter.test_portfolioWithOptionsExists_tryToExportThemIntoExcel_exportedCorrectly 1'
] = [
    [
        'طunluck',
        'putin-stock',
        'Put',
        '-330',
        '0',
        '-330,000',
        '0.00%',
        '0.00%',
        '0.00%',
        '1,000',
        '0',
        '900',
        '1402-10-11',
    ]
]

snapshots[
    'TestOptionExcelExporterAPI.test_portfolioExists_optionExportAPICalledWithWrongUUID_errorReturned 1'
] = b'{"detail":"Not found."}'

snapshots[
    'TestOptionExcelExporterAPI.test_userNotOwnerOfPortfolio_optionExportAPICalled_errorReturned 1'
] = b'{"detail":"Not found."}'
