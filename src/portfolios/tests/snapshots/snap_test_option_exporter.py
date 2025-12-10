# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc

from __future__ import unicode_literals
from snapshottest import GenericRepr, Snapshot


snapshots = Snapshot()

snapshots[
    'TestOptionExcelExporter.test_portfolioWithoutAnyOptionsExists_tryToExportThemIntoExcel_emptyExcelExportedCorrectly 1'
] = []

snapshots[
    'TestOptionExcelExporterAPI.test_portfolioExists_optionExportAPICalledWithWrongUUID_errorReturned 1'
] = b'{"detail":"Not found."}'
