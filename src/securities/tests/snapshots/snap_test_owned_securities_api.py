# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestOwnedSecuritiesAPI.test_portfolioWithOwnedSecuritiesExists_ownedSecuritiesCalled_allOK 1'
] = b'[{"id":"I_have_0_dogs","name":"security No.0","symbol":"sec-0","security_type":"stock"},{"id":"I_have_1_dogs","name":"security No.1","symbol":"sec-1","security_type":"stock"},{"id":"I_have_2_dogs","name":"security No.2","symbol":"sec-2","security_type":"stock"}]'
