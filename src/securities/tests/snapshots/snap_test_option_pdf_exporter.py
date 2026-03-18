# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestOptionPDFExporter.test_portfolioWithOptionsExists_tryToExportThemIntoPDF_exportedCorrectly 1'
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
    'TestOptionPDFExporter.test_portfolioWithoutAnyOptionsExists_tryToExportThemIntoPDF_emptyPDFEportedCorrectly 1'
] = []

snapshots[
    'TestOptionPDFExporterAPI.test_portfolioExists_optionPDFExportAPICalledWithWrongUUID_errorReturned 1'
] = b'{"detail":"Not found."}'

snapshots[
    'TestOptionPDFExporterAPI.test_userNotOwnerOfPortfolio_optionPDFExportAPICalled_errorReturned 1'
] = b'{"detail":"Not found."}'
