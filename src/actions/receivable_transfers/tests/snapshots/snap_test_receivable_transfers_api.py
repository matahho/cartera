# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestReceivableTransferAPI.test_receivableTransferDoesNotExists_createAPICalled_receivableTransferCreated 1'
] = b'{"total_receivable_volume":10,"total_receivable_amount":10000,"security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"datetime":"2025-09-13T12:00:00Z","payday":"2025-09-25"}'

snapshots[
    'TestReceivableTransferAPI.test_receivableTransferExists_updateAPICalled_receivableTransferUpdated 1'
] = b'{"total_receivable_volume":10,"total_receivable_amount":2000,"security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"datetime":"2023-01-01T12:00:00Z","payday":"2023-09-09"}'
