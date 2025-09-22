# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestReceivableTransferAPI.test_receivableTransferExists_updateAPICalled_receivableTransferUpdated 1'
] = b'{"security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"uuid":"ef93070f-b1dc-4f57-9671-e415d7b1c9f2","action_type":"receivable_transfer","datetime":"2023-01-01T12:00:00Z","payday":"2023-09-09","total_receivable_volume":10,"total_receivable_amount":2000}'
