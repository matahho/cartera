# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestDPSAPI.test_dpsExists_updateAPICalled_dpsUpdated 1'
] = b'{"security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"share_count":2000,"uuid":"ef93070f-b1dc-4f57-9671-e415d7b1c9e2","action_type":"dps","datetime":"2023-01-01T12:00:00Z","dividend_per_share":4000.0,"payday":"2023-09-09"}'
