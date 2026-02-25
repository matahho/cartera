# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestBuyActionAPI.test_buyActionExists_updateWithPUT_methodNotAllowed 1'
] = b'{"detail":"Method \\"PUT\\" not allowed."}'

snapshots[
    'TestBuyActionAPI.test_createBuy_managerNotOwnerOfPortfolio_permissionErrorReturned 1'
] = b'{"detail":"Not found."}'

snapshots[
    'TestBuyActionAPI.test_createBuy_securityNotValid_400 1'
] = b'{"security_id":["Security does not exist"]}'

snapshots['TestBuyActionAPI.test_deleteBuy_checkIfDeleted_allOK 1'] = b''

snapshots[
    'TestBuyActionAPI.test_readAccessPortfolioExists_tryToCreateBuyAction_errorReturned 1'
] = b'{"detail":"You do not have permission to perform this action."}'

snapshots[
    'TestBuyActionAPI.test_readAccessPortfolioExists_tryToDeleteBuyAction_errorReturned 1'
] = b'{"detail":"You do not have permission to perform this action."}'

snapshots[
    'TestBuyActionAPI.test_readAccessPortfolioExists_tryToEditBuyAction_errorReturned 1'
] = b'{"detail":"You do not have permission to perform this action."}'

snapshots[
    'TestBuyActionAPI.test_updateBuy_checkIfUpdated_allOK 1'
] = b'{"uuid":"19a81ad9-3a66-4a30-879d-d2aaa58bd3ff","inoperative_price":100,"total_value":20000,"volume":200,"datetime":"2023-01-05T12:00:00Z","security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"commissions":{"brokers_commission_amount":0,"bourse_retail_trades_commission_amount":0,"central_depository_commission_amount":0,"IT_management_commission_amount":0,"bourse_supervision_commission_amount":0,"rayan_commission_amount":0,"tax_commission_amount":0}}'

snapshots[
    'TestBuyActionAPI.test_updateBuy_portfolioIDIncorrectButBelongToManager_NotFound 1'
] = b'{"detail":"Not found."}'

snapshots[
    'TestBuyActionAPI.test_updateBuy_portfolioNotBelongToManager_permissionErrorReturned 1'
] = b'{"detail":"Not found."}'
