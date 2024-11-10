# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestStockRightUsageAPI.test_securityIsNotStockRight_createUsageAPICalled_badRequestErrorReturned 1'
] = b'{"stock_right_security_id":["Provided security is not type of a stock right security"]}'

snapshots[
    'TestStockRightUsageAPI.test_stockRightDoesNotExists_createUsageAPICalled_badRequestReturned 1'
] = b'{"stock_right_security_id":["Security with given ID does not exists"]}'

snapshots[
    'TestStockRightUsageAPI.test_stockRightExists_createUsageAPICalled_usageCreated 1'
] = b'{"used_volume":1000,"stock_right_security":{"id":"9090","name":"sec2-stock-right","symbol":"bar\xd8\xad","security_type":"stock_right"},"datetime":"2023-10-10T12:00:00Z","original_security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"}}'

snapshots[
    'TestStockRightUsageAPI.test_stockRightUsageExists_deleteUsageAPICalled_deletedSuccessfully 1'
] = b''

snapshots[
    'TestStockRightUsageAPI.test_stockRightUsageExists_editUsageAPICalledAndStockRightIdProvided_noErrorRaised 1'
] = b'{"used_volume":9091,"stock_right_security":{"id":"9090","name":"sec2-stock-right","symbol":"bar\xd8\xad","security_type":"stock_right"},"datetime":"2023-10-10T12:00:00Z","original_security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"}}'

snapshots[
    'TestStockRightUsageAPI.test_stockRightUsageExists_editUsageAPICalled_deletedSuccessfully 1'
] = b'{"used_volume":2000,"stock_right_security":{"id":"9090","name":"sec2-stock-right","symbol":"bar\xd8\xad","security_type":"stock_right"},"datetime":"2023-10-10T12:00:00Z","original_security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"}}'
