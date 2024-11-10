# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestSecurityWithdrawalAPI.test_createSecurityWithdrawal_managerNotOwnerOfPortfolio_permissionErrorReturned 1'
] = b'{"detail":"You do not have permission to perform this action."}'

snapshots[
    'TestSecurityWithdrawalAPI.test_createSecurityWithdrawal_securityNotValid_400 1'
] = b'{"security_id":["Security does not exist"]}'

snapshots[
    'TestSecurityWithdrawalAPI.test_portfolioExists_createAPICalled_securityWithdrawalCreated 1'
] = b'{"datetime":"2023-01-05T12:00:00Z","security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"withdrawal_volume":200,"withdrawal_price":100,"redemption_nav_per_unit":100.0}'

snapshots[
    'TestSecurityWithdrawalAPI.test_securityWithdrawalExists_deleteSecurityWithdrawal_securityWithdrawalDeleted 1'
] = b''

snapshots[
    'TestSecurityWithdrawalAPI.test_securityWithdrawalExists_updateSecurityWithdrawal_securityWithdrawalUpdatedCorrectly 1'
] = b'{"datetime":"2023-01-05T12:00:00Z","security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"withdrawal_volume":200,"withdrawal_price":100,"redemption_nav_per_unit":170.0}'

snapshots[
    'TestSecurityWithdrawalAPI.test_updateSecurityWithdrawal_portfolioIDIncorrectButBelongToManager_NotFound 1'
] = b'{"detail":"Not found."}'

snapshots[
    'TestSecurityWithdrawalAPI.test_updateSecurityWithdrawal_portfolioNotBelongToManager_permissionErrorReturned 1'
] = b'{"detail":"You do not have permission to perform this action."}'
