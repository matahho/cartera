# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestCheckoutAndDepositDeleteAPI.test_checkoutAndDepositExists_updateAPICalled_checkoutUpdatedCorrectly 1'
] = b'{"security":{"id":"9090","name":"sec2-stock-right","symbol":"bar\xd8\xad","security_type":"stock_right"},"uuid":"39b903ec-0ec0-4d29-bad4-07c63edff391","action_type":"checkout_and_deposit","datetime":"2023-10-12T12:10:12Z","amount":21232}'
