# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestStockRightDismissalsAPI.test_securityIsNotStockRight_createDismissalAPICalled_badRequestErrorReturned 1'
] = b'{"stock_right_security_id":["Provided security is not type of a stock right security"]}'

snapshots[
    'TestStockRightDismissalsAPI.test_stockRightDismissalExists_deleteDismissalAPICalled_deletedSuccessfully 1'
] = b''

snapshots[
    'TestStockRightDismissalsAPI.test_stockRightDismissalExists_editDismissalAPICalledWithNewSecurityID_editedSuccessfullyAndSecurityIgnored 1'
] = b'{"dismissed_volume":2000,"total_receivable_amount":6000000,"stock_right_security":{"id":"9090","name":"sec2-stock-right","symbol":"bar\xd8\xad","security_type":"stock_right"},"datetime":"2023-10-10T12:00:00Z"}'

snapshots[
    'TestStockRightDismissalsAPI.test_stockRightDismissalExists_editDismissalAPICalled_deletedSuccessfully 1'
] = b'{"dismissed_volume":2000,"total_receivable_amount":6000000,"stock_right_security":{"id":"9090","name":"sec2-stock-right","symbol":"bar\xd8\xad","security_type":"stock_right"},"datetime":"2023-10-10T12:00:00Z"}'

snapshots[
    'TestStockRightDismissalsAPI.test_stockRightDoesNotExists_createDismissalAPICalled_badRequestReturned 1'
] = b'{"stock_right_security_id":["Security with given ID does not exists"]}'

snapshots[
    'TestStockRightDismissalsAPI.test_stockRightExists_createDismissalsAPICalled_dismissalCreated 1'
] = b'{"dismissed_volume":1000,"total_receivable_amount":2000000,"stock_right_security":{"id":"9090","name":"sec2-stock-right","symbol":"bar\xd8\xad","security_type":"stock_right"},"datetime":"2023-10-10T12:00:00Z"}'
