# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestInvestmentYieldsAPI.test_createYield_managerNotOwnerOfPortfolio_permissionErrorReturned 1'
] = b'{"detail":"You do not have permission to perform this action."}'

snapshots[
    'TestInvestmentYieldsAPI.test_createYield_securityIsNotValid_Error400 1'
] = b'{"security_id":["Security does not exist"]}'

snapshots[
    'TestInvestmentYieldsAPI.test_createYield_securityIsOutOfExchangeFund_createdSuccessfully 1'
] = b'{"total_value":999999,"datetime":"2023-01-05T12:00:00Z","security":{"id":"an_id_is_here_out_fund","name":"foo_out_fund","symbol":"bar_out_fund","security_type":"out_of_exchange_fund"}}'

snapshots[
    'TestInvestmentYieldsAPI.test_deleteYield_checkIfItHasBeenDeleted_allOK 1'
] = b''

snapshots[
    'TestInvestmentYieldsAPI.test_updateYield_checkIfIfHasBeenUpdated_allOK 1'
] = b'{"total_value":999999,"datetime":"2023-01-05T12:00:00Z","security":{"id":"394","name":"fund_sec","symbol":"fund1","security_type":"fund"}}'

snapshots[
    'TestInvestmentYieldsAPI.test_updateYield_portfolioIDIncorrectButBelongToManager_NotFound 1'
] = b'{"detail":"Not found."}'

snapshots[
    'TestInvestmentYieldsAPI.test_updateYield_portfolioNotBelongToManager_permissionErrorReturned 1'
] = b'{"detail":"You do not have permission to perform this action."}'

snapshots[
    'TestInvestmentYieldsAPI.test_yieldActionExists_updateWithPUT_methodNotAllowed 1'
] = b'{"detail":"Method \\"PUT\\" not allowed."}'
