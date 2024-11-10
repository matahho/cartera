# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestOptionSettlementAPI.test_longCallOptionExists_settlementAPICalledWithInvalidInputs_errorReturned 1'
] = b'{"dismissed_volume":["Ensure this value is greater than or equal to 0."]}'

snapshots[
    'TestOptionSettlementAPI.test_longCallOptionExists_settlementAPICalledWithInvalidInputs_errorReturned 2'
] = b'{"cash_settlement_volume":["Ensure this value is greater than or equal to 0."]}'

snapshots[
    'TestOptionSettlementAPI.test_longCallOptionExists_settlementAPICalledWithInvalidInputs_errorReturned 3'
] = b'{"physical_settlement_volume":["Ensure this value is greater than or equal to 0."]}'

snapshots[
    'TestOptionSettlementAPI.test_longCallOptionExists_settlementAPICalled_settledSuccesfully 1'
] = b'{"security":{"id":"9029","name":"pullout-stock","symbol":"\xd8\xb6unluck","security_type":"option"},"underlying_asset_price":1300,"dismissed_volume":20,"cash_settlement_volume":40,"physical_settlement_volume":40,"datetime":"2023-10-11T12:00:00Z"}'

snapshots[
    'TestOptionSettlementAPI.test_longCallSettlementExists_upateAPICalled_modelUpdatedCorrectly 1'
] = b'{"underlying_asset_price":800,"dismissed_volume":20,"cash_settlement_volume":40,"physical_settlement_volume":40,"datetime":"2023-10-11T12:00:00Z"}'

snapshots[
    'TestOptionSettlementAPI.test_longPutOptionExists_settlementAPICalled_settledSuccesfully 1'
] = b'{"security":{"id":"9089","name":"putin-stock","symbol":"\xd8\xb7unluck","security_type":"insurer_option"},"underlying_asset_price":800,"dismissed_volume":20,"cash_settlement_volume":40,"physical_settlement_volume":40,"datetime":"2023-10-11T12:00:00Z"}'

snapshots[
    'TestOptionSettlementAPI.test_longPutSettlementExists_upateAPICalled_modelUpdatedCorrectly 1'
] = b'{"underlying_asset_price":800,"dismissed_volume":20,"cash_settlement_volume":40,"physical_settlement_volume":40,"datetime":"2023-10-11T12:00:00Z"}'

snapshots[
    'TestOptionSettlementAPI.test_shortCallOptionExists_settlementAPICalled_settledSuccesfully 1'
] = b'{"security":{"id":"9029","name":"pullout-stock","symbol":"\xd8\xb6unluck","security_type":"option"},"underlying_asset_price":1300,"dismissed_volume":-20,"cash_settlement_volume":-40,"physical_settlement_volume":-40,"datetime":"2023-10-11T12:00:00Z"}'

snapshots[
    'TestOptionSettlementAPI.test_shortCallSettlementExists_upateAPICalledWithInvalidFields_invalidFieldsIgnored 1'
] = b'{"underlying_asset_price":800,"dismissed_volume":-20,"cash_settlement_volume":-40,"physical_settlement_volume":-40,"datetime":"2023-10-11T12:00:00Z"}'

snapshots[
    'TestOptionSettlementAPI.test_shortCallSettlementExists_upateAPICalledWithSomeFields_invalidFieldsIgnored 1'
] = b'{"underlying_asset_price":800,"dismissed_volume":0,"cash_settlement_volume":-40,"physical_settlement_volume":-50,"datetime":"2023-10-11T12:00:00Z"}'

snapshots[
    'TestOptionSettlementAPI.test_shortCallSettlementExists_upateAPICalled_modelUpdatedCorrectly 1'
] = b'{"underlying_asset_price":800,"dismissed_volume":-20,"cash_settlement_volume":-40,"physical_settlement_volume":-40,"datetime":"2023-10-11T12:00:00Z"}'

snapshots[
    'TestOptionSettlementAPI.test_shortPutOptionExists_settlementAPICalledWithInvalidInput_errorReturned 1'
] = b'{"dismissed_volume":["Ensure this value is greater than or equal to 0."]}'

snapshots[
    'TestOptionSettlementAPI.test_shortPutOptionExists_settlementAPICalledWithInvalidInput_errorReturned 2'
] = b'{"cash_settlement_volume":["Ensure this value is greater than or equal to 0."]}'

snapshots[
    'TestOptionSettlementAPI.test_shortPutOptionExists_settlementAPICalledWithInvalidInput_errorReturned 3'
] = b'{"physical_settlement_volume":["Ensure this value is greater than or equal to 0."]}'

snapshots[
    'TestOptionSettlementAPI.test_shortPutOptionExists_settlementAPICalled_settledSuccesfully 1'
] = b'{"security":{"id":"9089","name":"putin-stock","symbol":"\xd8\xb7unluck","security_type":"insurer_option"},"underlying_asset_price":800,"dismissed_volume":-20,"cash_settlement_volume":-40,"physical_settlement_volume":-40,"datetime":"2023-10-11T12:00:00Z"}'

snapshots[
    'TestOptionSettlementAPI.test_shortPutSettlementExists_upateAPICalled_modelUpdatedCorrectly 1'
] = b'{"underlying_asset_price":800,"dismissed_volume":-20,"cash_settlement_volume":-40,"physical_settlement_volume":-40,"datetime":"2023-10-11T12:00:00Z"}'
