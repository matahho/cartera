# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestCheckoutAndWithdrawalsAPI.test_checkoutAndWithdrawalExists_updateAPICalled_checkoutAndWithdrawalUpdated 1'
] = b'{"security":{"id":"9090","name":"sec2-stock-right","symbol":"bar\xd8\xad","security_type":"stock_right"},"uuid":"28628d0d-55e4-4bbc-a156-e93b77a1dc6c","action_type":"checkout_and_withdrawal","datetime":"2023-10-12T12:10:12Z","amount":21232,"redemption_nav_per_unit":3000.0}'
