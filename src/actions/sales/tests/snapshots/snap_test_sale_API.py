# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestSaleActionAPI.test_createSale_managerNotOwnerOfPortfolio_permissionErrorReturned 1'
] = b'{"detail":"You do not have permission to perform this action."}'

snapshots[
    'TestSaleActionAPI.test_createSale_securityNotValid_400 1'
] = b'{"security_id":["Security does not exist"]}'

snapshots['TestSaleActionAPI.test_deleteSale_checkIfDeleted_allOK 1'] = b''

snapshots[
    'TestSaleActionAPI.test_updateSale_checkIfUpdated_allOK 1'
] = b'{"uuid":"29a81ad9-3a66-4a30-879d-d2aaa58bd3ff","inoperative_price":100,"volume":200,"total_value":20000,"datetime":"2023-01-05T12:00:00Z","security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"}}'

snapshots[
    'TestSaleActionAPI.test_updateSale_portfolioIDIncorrectButBelongToManager_NotFound 1'
] = b'{"detail":"Not found."}'

snapshots[
    'TestSaleActionAPI.test_updateSale_portfolioNotBelongToManager_permissionErrorReturned 1'
] = b'{"detail":"You do not have permission to perform this action."}'
