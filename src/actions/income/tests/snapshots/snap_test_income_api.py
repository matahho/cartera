# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots['TestIncomeAPI.test_incomeActionExists_deleteAPICalled_actionDeleted 1'] = b''

snapshots[
    'TestIncomeAPI.test_incomeActionExists_tryToUpdateIncomeUsingAPI_updatedCorrectly 1'
] = b'{"amount":200,"uuid":"9661d694-9197-4377-ae0e-8d025e9a2e47","datetime":"2020-01-01T12:50:00Z","portfolio_manager_description":"Random very new description"}'

snapshots[
    'TestIncomeAPI.test_noActionExists_tryToCreateIncomeWithInvalidAmount_properErrorRaised 1'
] = b'{"amount":["Ensure this value is greater than or equal to 0."]}'

snapshots[
    'TestIncomeAPI.test_noActionExists_tryToCreateNewIncomeButManagerNotOwnerOfPortfolio_permissionErrorRaised 1'
] = b'{"detail":"You do not have permission to perform this action."}'
