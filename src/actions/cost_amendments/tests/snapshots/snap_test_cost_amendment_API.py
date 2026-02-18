# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestCostAmendmentAPI.test_updateCostAmendmentAPICalled_checkIfUpdated_allOK 1'
] = b'{"uuid":"e5711841-d888-4d01-9b6d-e9d420ebe01e","change_amount":1000,"datetime":"2023-01-05T12:00:00Z","security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"}}'
