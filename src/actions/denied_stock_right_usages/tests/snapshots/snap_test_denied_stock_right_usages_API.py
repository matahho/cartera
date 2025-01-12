# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestDeniedStockRightUsagesAPI.test_deniedStockRightUsagesExists_deniedStockRightUsagesDeleteAPICalled_deletedSuccessfully 1'
] = b''

snapshots[
    'TestDeniedStockRightUsagesAPI.test_deniedStockRightUsagesExists_editDeniedStockRightUsagesAPICalledAndStockRightIdProvided_noErrorRaised 1'
] = b'{"used_volume":9091,"stock_right_security":{"id":"9090","name":"sec2-stock-right","symbol":"bar\xd8\xad","security_type":"stock_right"},"datetime":"2023-10-10T12:00:00Z","original_security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"}}'

snapshots[
    'TestDeniedStockRightUsagesAPI.test_deniedStockRightUsagesExists_editDeniedStockRightUsagesAPICalled_editedSuccessfully 1'
] = b'{"used_volume":2000,"stock_right_security":{"id":"9090","name":"sec2-stock-right","symbol":"bar\xd8\xad","security_type":"stock_right"},"datetime":"2023-10-10T12:00:00Z","original_security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"}}'

snapshots[
    'TestDeniedStockRightUsagesAPI.test_securityIsNotStockRight_createDeniedStockRightUsagesAPICalled_badRequestErrorReturned 1'
] = b'{"stock_right_security_id":["Provided security is not type of a stock right security"]}'

snapshots[
    'TestDeniedStockRightUsagesAPI.test_stockRightDoesNotExists_createDeniedStockRightUsagesAPICalled_badRequestReturned 1'
] = b'{"stock_right_security_id":["Security with given ID does not exists"]}'

snapshots[
    'TestDeniedStockRightUsagesAPI.test_stockRightExists_createDeniedAPICalled_deniedStockRighUsagesCreated 1'
] = b'{"used_volume":1000,"stock_right_security":{"id":"9090","name":"sec2-stock-right","symbol":"bar\xd8\xad","security_type":"stock_right"},"datetime":"2023-10-10T12:00:00Z","original_security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"}}'
