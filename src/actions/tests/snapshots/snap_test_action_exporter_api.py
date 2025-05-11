# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestActionExcelExporterAPI.test_portfolioExists_actionExportAPICalledWithWrongUUID_errorReturned 1'
] = b'{"detail":"Not found."}'

snapshots[
    'TestActionExcelExporterAPI.test_userNotOwnerOfPortfolio_actionExportAPICalled_errorReturned 1'
] = b'{"detail":"You do not have permission to perform this action."}'
