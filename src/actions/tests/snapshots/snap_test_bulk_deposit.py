# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestBulkDepositAPI.test_portfolioExists_bulkDepositAPICalledWithEmptyStringSecurityDeposits_Error400 1'
] = b'{"security_deposits":{"non_field_errors":["Expected a list of items but got type \\"str\\"."]}}'

snapshots[
    'TestBulkDepositAPI.test_portfolioExists_bulkDepositAPICalledWithZeroIssuanceNavPerUnit_Error400 1'
] = b'{"issuance_nav_per_unit":["Issuance NAV per unit must not be zero."]}'

snapshots[
    'TestBulkDepositAPI.test_portfolioExists_bulkDepositAPICalledWithoutCashDepositsAndSecurityDeposits_Error400 1'
] = b'{"non_field_errors":["At least one of the cash deposit or security deposits must be filled."]}'

snapshots[
    'TestBulkDepositAPI.test_portfolioExists_bulkDepositAPICalledWithoutCashDepositsAndSecurityDeposits_Error400 2'
] = b'{"non_field_errors":["At least one of the cash deposit or security deposits must be filled."]}'

snapshots[
    'TestBulkDepositAPI.test_portfolioExists_bulkDepositAPICalledWithoutCashDepositsAndSecurityDeposits_Error400 3'
] = b'{"cash_deposit":["A valid integer is required."]}'

snapshots[
    'TestBulkDepositAPI.test_portfolioExists_bulkDepositAPICalledWithoutCashDepositsAndSecurityDeposits_Error400 4'
] = b'{"cash_deposit":["A valid integer is required."]}'

snapshots[
    'TestBulkDepositAPI.test_portfolioExists_bulkDepositAPICalledWithoutCashDepositsAndSecurityDeposits_Error400 5'
] = b'{"non_field_errors":["At least one of the cash deposit or security deposits must be filled."]}'

snapshots[
    'TestBulkDepositAPI.test_portfolioExists_bulkDepositAPICalledWithoutCashDepositsAndSecurityDeposits_Error400 6'
] = b'{"cash_deposit":["A valid integer is required."]}'

snapshots[
    'TestBulkDepositAPI.test_portfolioExists_bulkDepositAPICalledWithoutCashDepositsAndSecurityDeposits_Error400 7'
] = b'{"cash_deposit":["A valid integer is required."]}'

snapshots[
    'TestBulkDepositAPI.test_portfolioExists_bulkDepositAPICalledWithoutCashDepositsAndSecurityDeposits_Error400 8'
] = b'{"non_field_errors":["At least one of the cash deposit or security deposits must be filled."]}'

snapshots[
    'TestBulkDepositAPI.test_portfolioExists_bulkDepositAPICalledWithoutCashDepositsAndSecurityDeposits_Error400 9'
] = b'{"cash_deposit":["A valid integer is required."]}'

snapshots[
    'TestBulkDepositAPI.test_portfolioExists_bulkDepositAPICalledWithoutCashDeposits_securityDepositCreated 1'
] = b'{"datetime":"2024-06-18T09:01:41.660000Z","issuance_nav_per_unit":1720,"cash_deposit":null,"security_deposits":[{"security_id":"I_have_0_dogs","deposit_price":4200,"deposit_volume":10000,"total_paid_amount":42000000},{"security_id":"I_have_1_dogs","deposit_price":5100,"deposit_volume":10000,"total_paid_amount":51000000}]}'

snapshots[
    'TestBulkDepositAPI.test_portfolioExists_bulkDepositAPICalledWithoutCashDeposits_securityDepositCreated 2'
] = b'{"datetime":"2024-06-18T09:01:41.660000Z","issuance_nav_per_unit":1720,"cash_deposit":null,"security_deposits":[{"security_id":"I_have_0_dogs","deposit_price":4200,"deposit_volume":10000,"total_paid_amount":42000000},{"security_id":"I_have_1_dogs","deposit_price":5100,"deposit_volume":10000,"total_paid_amount":51000000}]}'

snapshots[
    'TestBulkDepositAPI.test_portfolioExists_bulkDepositAPICalledWithoutCashDeposits_securityDepositCreated 3'
] = b'{"datetime":"2024-06-18T09:01:41.660000Z","issuance_nav_per_unit":1720,"cash_deposit":null,"security_deposits":[{"security_id":"I_have_0_dogs","deposit_price":4200,"deposit_volume":10000,"total_paid_amount":42000000},{"security_id":"I_have_1_dogs","deposit_price":5100,"deposit_volume":10000,"total_paid_amount":51000000}]}'

snapshots[
    'TestBulkDepositAPI.test_portfolioExists_bulkDepositAPICalledWithoutIssuanceNavPerUnit_Error400 1'
] = b'{"issuance_nav_per_unit":["This field is required."]}'

snapshots[
    'TestBulkDepositAPI.test_portfolioExists_bulkDepositAPICalledWithoutIssuanceNavPerUnit_Error400 2'
] = b'{"issuance_nav_per_unit":["This field may not be null."]}'

snapshots[
    'TestBulkDepositAPI.test_portfolioExists_bulkDepositAPICalledWithoutIssuanceNavPerUnit_Error400 3'
] = b'{"issuance_nav_per_unit":["A valid integer is required."]}'

snapshots[
    'TestBulkDepositAPI.test_portfolioExists_bulkDepositAPICalledWithoutSecurityDeposits_depositCreated 1'
] = b'{"datetime":"2024-06-18T09:01:41.660000Z","issuance_nav_per_unit":1720,"cash_deposit":820000000,"security_deposits":null}'

snapshots[
    'TestBulkDepositAPI.test_portfolioExists_bulkDepositAPICalledWithoutSecurityDeposits_depositCreated 2'
] = b'{"datetime":"2024-06-18T09:01:41.660000Z","issuance_nav_per_unit":1720,"cash_deposit":820000000,"security_deposits":null}'

snapshots[
    'TestBulkDepositAPI.test_portfolioExists_bulkDepositAPICalledWithoutSecurityDeposits_depositCreated 3'
] = b'{"datetime":"2024-06-18T09:01:41.660000Z","issuance_nav_per_unit":1720,"cash_deposit":820000000,"security_deposits":[]}'

snapshots[
    'TestBulkDepositAPI.test_portfolioExists_bulkDepositAPICalled_securityDepositsAndDepositCreated 1'
] = b'{"datetime":"2024-06-18T09:01:41.660000Z","issuance_nav_per_unit":1720,"cash_deposit":820000000,"security_deposits":[{"security_id":"I_have_0_dogs","deposit_price":4200,"deposit_volume":10000,"total_paid_amount":42000000},{"security_id":"I_have_1_dogs","deposit_price":5100,"deposit_volume":10000,"total_paid_amount":51000000}]}'
