# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestDepositActionAPI.test_createDeposit_managerNotOwnerOfPortfolio_permissionErrorReturned 1'
] = b'{"detail":"You do not have permission to perform this action."}'

snapshots['TestDepositActionAPI.test_deleteDeposit_checkIfDeleted_allOK 1'] = b''

snapshots[
    'TestDepositActionAPI.test_updateDeposit_checkIfUpdated_allOK 1'
] = b'{"uuid":"b9a81ad9-3a66-4a30-879d-d2aaa58bd3ff","issuance_nav_per_unit":100.0,"issued_units":200.0,"datetime":"2023-01-05T12:00:00Z"}'

snapshots[
    'TestDepositActionAPI.test_updateDeposit_portfolioIDIncorrectButBelongToManager_NotFound 1'
] = b'{"detail":"Not found."}'

snapshots[
    'TestDepositActionAPI.test_updateDeposit_portfolioNotBelongToManager_permissionErrorReturned 1'
] = b'{"detail":"You do not have permission to perform this action."}'
