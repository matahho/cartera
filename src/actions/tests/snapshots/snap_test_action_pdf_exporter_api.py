# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestActionPDFExporterAPI.test_portfolioExists_actionPDFExportAPICalledWithWrongUUID_errorReturned 1'
] = b'{"detail":"Not found."}'

snapshots[
    'TestActionPDFExporterAPI.test_userNotOwnerOfPortfolio_actionPDFExportAPICalled_errorReturned 1'
] = b'{"detail":"You do not have permission to perform this action."}'
