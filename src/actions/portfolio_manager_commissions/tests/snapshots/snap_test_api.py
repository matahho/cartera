# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestPortfolioManagerCommissionAPI.test_createPortfolioManagerCommission_managerNotOwnerOfPortfolio_permissionErrorReturned 1'
] = b'{"detail":"You do not have permission to perform this action."}'

snapshots[
    'TestPortfolioManagerCommissionAPI.test_deletePortfolioManagerCommission_checkIfDeleted_allOK 1'
] = b''

snapshots[
    'TestPortfolioManagerCommissionAPI.test_updatePortfolioManagerCommission_checkIfUpdated_allOK 1'
] = b'{"amount":2000.0,"uuid":"417df166-a5c0-447a-ae81-951ed6b40dcf","datetime":"2023-01-05T12:00:00Z","portfolio_manager_description":"There is a sample description"}'

snapshots[
    'TestPortfolioManagerCommissionAPI.test_updatePortfolioManagerCommission_portfolioIDIncorrectButBelongToManager_NotFound 1'
] = b'{"detail":"Not found."}'

snapshots[
    'TestPortfolioManagerCommissionAPI.test_updatePortfolioManagerCommission_portfolioNotBelongToManager_permissionErrorReturned 1'
] = b'{"detail":"You do not have permission to perform this action."}'
