# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestReceivableExcelExporter.test_portfolioWithSomeReceivables_tryToExportThemIntoExcel_exportedCorrectly 1'
] = [
    ['bar', '1402/07/18', 'Dismissed Stock Right', '100.0', '100', '10,000', '-', 'No'],
    ['bar', '1402/07/18', 'Dismissed Stock Right', '101.0', '101', '10,201', '-', 'No'],
    ['bar', '1402/07/18', 'Dismissed Stock Right', '102.0', '102', '10,404', '-', 'No'],
    ['bar', '1402/07/18', 'Dismissed Stock Right', '103.0', '103', '10,609', '-', 'No'],
    ['bar', '1402/07/18', 'Dismissed Stock Right', '104.0', '104', '10,816', '-', 'No'],
    ['bar', '1402/07/18', 'Dismissed Stock Right', '105.0', '105', '11,025', '-', 'No'],
    ['bar', '1402/07/18', 'Dismissed Stock Right', '106.0', '106', '11,236', '-', 'No'],
    ['bar', '1402/07/18', 'Dismissed Stock Right', '107.0', '107', '11,449', '-', 'No'],
    ['bar', '1402/07/18', 'Dismissed Stock Right', '108.0', '108', '11,664', '-', 'No'],
    ['bar', '1402/07/18', 'Dismissed Stock Right', '109.0', '109', '11,881', '-', 'No'],
]

snapshots[
    'TestReceivableExcelExporterAPI.test_portfolioExists_exportAPICalledWithWrongUUID_errorReturned 1'
] = b'{"detail":"Not found."}'

snapshots[
    'TestReceivableExcelExporterAPI.test_userNotOwnerOfPortfolio_RecievableExportAPICalled_errorReturned 1'
] = b'{"detail":"Not found."}'
