# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestAllActionsAPI.test_actionsExistsWithSameDatetime_allActionsAPICalled_remainingBalanceCalculatedCorrectly 1'
] = b'{"count":2,"next":null,"previous":null,"results":[{"action_type":"withdrawal","datetime":"2023-01-01T13:00:00Z","id":"e6ac7a1e-733b-4d32-8936-dccff8b621e3","details":{"redemption_nav_per_unit":100.0,"redeemed_units":100.0},"description":"Redeemed 100.0 units with value of 100.0 Rials per unit.","balance_change":-10000.0,"remaining_balance":0},{"action_type":"deposit","datetime":"2023-01-01T12:00:00Z","id":"f9178356-b180-49fe-b271-1a80275d5e36","details":{"issuance_nav_per_unit":100.0,"issued_units":100.0},"description":"Issued 100.0 units with price of 100.0 Rials per unit.","balance_change":10000.0,"remaining_balance":10000.0}],"total_pages":1}'
