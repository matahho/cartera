# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestCheckoutAndWithdrawalsAPI.test_checkoutAndWithdrawalExists_updateAPICalled_checkoutAndWithdrawalUpdated 1'
] = b'{"security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"uuid":"28628d0d-55e4-4bbc-a156-e93b77a1dc6c","action_type":"checkout_and_withdrawal","datetime":"2023-01-01T12:00:00Z","amount":1000.0,"redemption_nav_per_unit":3000.0}'
