# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot

snapshots = Snapshot()


snapshots[
    'TestCapitalRaiseAPI.test_userOwnASecurity_capitalRaiseWithInvalidSharePremiumData_BadRequestErrorReturnedByDRFExHandler 1'
] = b'{"detail":{"non_field_error":"Error"}}'
