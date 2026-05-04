# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestTradeImportHandler.test_noActionExists_faceWithUnexpectedExceptionExcelImportMethod_handlerMarkRequestAsFailed 1'
] = 'Unknown error.'
