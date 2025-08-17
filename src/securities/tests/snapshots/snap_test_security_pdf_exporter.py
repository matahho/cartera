# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestSecurityPDFExporterAPI.test_portfolioExists_securityPDFExportAPICalledWithWrongUUID_errorReturned 1'
] = b'{"detail":"Not found."}'

snapshots[
    'TestSecurityPDFExporterAPI.test_userNotOwnerOfPortfolio_SecurityPDFExportAPICalled_errorReturned 1'
] = b'{"detail":"You do not have permission to perform this action."}'

snapshots[
    'TestSecurityPDFExporterAPI.test_portfolioExists_securityPDFExportAPICalledWithWrongUUID_errorReturned 1'
] = b'{"detail":"Not found."}'

snapshots[
    'TestSecurityPDFExporterAPI.test_userNotOwnerOfPortfolio_SecurityPDFExportAPICalled_errorReturned 1'
] = b'{"detail":"Not found."}'
