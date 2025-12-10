# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestOptionExcelExporter.test_portfolioWithOptionsExists_tryToExportThemIntoExcel_exportedCorrectly 1'
] = b'[{"id":"9089","name":"putin-stock","symbol":"\xd8\xb7unluck","option_type":"put","volume":-330,"cost":0,"cost_per_share":-0.0,"value":-330000,"position":"short","strike_price":900,"expiration_date":"2024-01-01","underlying_asset":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"}}]'

snapshots[
    'TestOptionExcelExporter.test_portfolioWithoutAnyOptionsExists_tryToExportThemIntoExcel_emptyExcelExportedCorrectly 1'
] = []

snapshots[
    'TestOptionExcelExporterAPI.test_portfolioExists_optionExportAPICalledWithWrongUUID_errorReturned 1'
] = b'{"detail":"Not found."}'

snapshots[
    'TestOptionExcelExporterAPI.test_userNotOwnerOfPortfolio_optionExportAPICalled_errorReturned 1'
] = b'{"detail":"Not found."}'
