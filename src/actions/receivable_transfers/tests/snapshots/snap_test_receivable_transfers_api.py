# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestReceivableTransferAPI.test_receivableTransferDoesNotExists_createAPICalled_receivableTransferCreated 1'
] = {
    'datetime': '2025-09-13T12:00:00Z',
    'payday': '2025-09-25',
    'security': {
        'id': 'an_id_is_here',
        'name': 'foo',
        'security_type': 'stock',
        'symbol': 'bar',
    },
    'total_receivable_amount': 10000,
    'total_receivable_volume': 10,
}

snapshots[
    'TestReceivableTransferAPI.test_receivableTransferExists_updateAPICalled_receivableTransferUpdated 1'
] = {
    'datetime': '2023-01-01T12:00:00Z',
    'payday': '2023-09-09',
    'security': {
        'id': 'an_id_is_here',
        'name': 'foo',
        'security_type': 'stock',
        'symbol': 'bar',
    },
    'total_receivable_amount': 2000,
    'total_receivable_volume': 10,
    'uuid': 'ef93070f-b1dc-4f57-9671-e415d7b1c9f2',
}
