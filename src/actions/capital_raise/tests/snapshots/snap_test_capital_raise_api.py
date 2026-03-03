# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestCapitalRaiseAPI.test_capitalRaiseExists_updateAPICalled_capitalRaisedUpdated 1'
] = b'{"issued_stock_rights":1000,"issued_bonus_shares":1000}'
