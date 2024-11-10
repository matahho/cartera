# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestSecurityDepositAPI.test_createSecurityDeposit_managerNotOwnerOfPortfolio_permissionErrorReturned 1'
] = b'{"detail":"You do not have permission to perform this action."}'

snapshots[
    'TestSecurityDepositAPI.test_createSecurityDeposit_securityNotValid_400 1'
] = b'{"security_id":["Security does not exist"]}'

snapshots[
    'TestSecurityDepositAPI.test_portfolioExists_createAPICalled_securityDepositCreated 1'
] = b'{"total_paid_amount":20000,"deposit_volume":200,"datetime":"2023-01-05T12:00:00Z","security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"deposit_price":100,"issuance_nav_per_unit":100}'

snapshots[
    'TestSecurityDepositAPI.test_securityDepositExists_deleteSecurityDeposit_securityDepositDeleted 1'
] = b''

snapshots[
    'TestSecurityDepositAPI.test_securityDepositExists_updateSecurityDeposit_securityDepositUpdatedCorrectly 1'
] = b'{"total_paid_amount":20000,"deposit_volume":200,"datetime":"2023-01-05T12:00:00Z","security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"deposit_price":100,"issuance_nav_per_unit":150}'

snapshots[
    'TestSecurityDepositAPI.test_updateSecurityDeposit_portfolioIDIncorrectButBelongToManager_NotFound 1'
] = b'{"detail":"Not found."}'

snapshots[
    'TestSecurityDepositAPI.test_updateSecurityDeposit_portfolioNotBelongToManager_permissionErrorReturned 1'
] = b'{"detail":"You do not have permission to perform this action."}'
