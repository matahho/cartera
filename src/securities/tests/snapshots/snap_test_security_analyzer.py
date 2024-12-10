# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestSecurityAnalyzer.test_securityExists_securityAnalyzerCalledWithoutPreviousSnapshot_snapshotSavedCorrectly 1'
] = {
    'cost': 4000.0,
    'lastOpenedPositionDatetime': '2024-10-01T10:10:10+00:00',
    'rehydratedAt': '2024-10-10T10:10:10+00:00',
    'securityEnigmaId': '9089',
    'soldValue': 10000,
    'soldValueSinceStart': 10000,
    'soldVolume': 100,
    'soldVolumeSinceStart': 100,
    'targetDate': '2024-10-10',
    'volume': 40,
}

snapshots[
    'TestSecurityAnalyzer.test_snapshotExists_securityAnalyzerCalled_newDataCalculatedCorrectly 1'
] = [
    {
        'cost': 4000.0,
        'lastOpenedPositionDatetime': '2024-10-01T10:10:10+00:00',
        'rehydratedAt': '2024-10-15T10:10:10+00:00',
        'securityEnigmaId': '9089',
        'soldValue': 10000,
        'soldValueSinceStart': 10000,
        'soldVolume': 100,
        'soldVolumeSinceStart': 100,
        'targetDate': '2024-10-10',
        'volume': 40,
    },
    {
        'cost': 24000.0,
        'lastOpenedPositionDatetime': '2024-10-01T10:10:10+00:00',
        'rehydratedAt': '2024-10-15T10:10:10+00:00',
        'securityEnigmaId': '9089',
        'soldValue': 10000,
        'soldValueSinceStart': 10000,
        'soldVolume': 100,
        'soldVolumeSinceStart': 100,
        'targetDate': '2024-10-15',
        'volume': 240,
    },
]
