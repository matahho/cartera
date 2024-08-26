# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestDDNImportRequestAPI.test_ddnRequestExists_getAPICalled_correctResponseReturned 1'
] = b'{"created":"2024-01-01T12:12:12Z","status":"pending","id":"c502ded7-7b1f-4e12-8350-542f022ce118"}'

snapshots[
    'TestDDNImportRequestAPI.test_ddnRequestExists_listAPICalled_correctResponseReturned 1'
] = b'[{"created":"2024-01-01T12:12:12Z","status":"pending","id":"c502ded7-7b1f-4e12-8350-542f022ce118"},{"created":"2024-01-01T12:12:15Z","status":"success","id":"c502ded7-7b1f-4e12-8350-542f022ce128"}]'
