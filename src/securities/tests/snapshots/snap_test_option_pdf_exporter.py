# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestOptionPDFExporter.test_portfolioWithOptionsExists_tryToExportThemIntoPDF_exportedCorrectly 1'
] = b'[{"id":"9089","name":"putin-stock","symbol":"\xd8\xb7unluck","option_type":"put","volume":-330,"cost":0,"cost_per_share":-0.0,"value":-330000,"position":"short","strike_price":900,"expiration_date":"2024-01-01","underlying_asset":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"}}]'

snapshots[
    'TestOptionPDFExporter.test_portfolioWithoutAnyOptionsExists_tryToExportThemIntoPDF_emptyPDFExportedCorrectly 1'
] = []

snapshots[
    'TestOptionPDFExporterAPI.test_portfolioExists_optionPDFExportAPICalledWithWrongUUID_errorReturned 1'
] = b'{"detail":"Not found."}'

snapshots[
    'TestOptionPDFExporterAPI.test_userNotOwnerOfPortfolio_optionPDFExportAPICalled_errorReturned 1'
] = b'{"detail":"Not found."}'
