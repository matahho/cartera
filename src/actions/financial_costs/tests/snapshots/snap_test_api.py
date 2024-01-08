# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestFinancialCostAPI.test_createFinancialCost_managerNotOwnerOfPortfolio_permissionErrorReturned 1'
] = b'{"detail":"You do not have permission to perform this action."}'

snapshots['TestFinancialCostAPI.test_deleteFinancialCost_checkIfDeleted_allOK 1'] = b''

snapshots[
    'TestFinancialCostAPI.test_updateFinancialCost_checkIfUpdated_allOK 1'
] = b'{"amount":2000.0,"uuid":"8f8520ed-5346-45e0-a56b-81563ced31ab","datetime":"2023-01-05T12:00:00Z"}'

snapshots[
    'TestFinancialCostAPI.test_updateFinancialCost_portfolioIDIncorrectButBelongToManager_NotFound 1'
] = b'{"detail":"Not found."}'

snapshots[
    'TestFinancialCostAPI.test_updateFinancialCost_portfolioNotBelongToManager_permissionErrorReturned 1'
] = b'{"detail":"You do not have permission to perform this action."}'
