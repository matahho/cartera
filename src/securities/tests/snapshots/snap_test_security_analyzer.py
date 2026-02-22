# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestSecurityAnalyzer.test_aSnapshotExistsForYesterday_aNewInvestmentYieldActionAfterExisitingSnapshotHasHappended_newSnapshotIsCreated 1'
] = [
    {
        'cost': 20000,
        'dps': 0,
        'investment_yield': 0,
        'lastOpenedPositionDatetime': '2024-10-09T10:10:10+00:00',
        'securityEnigmaId': '394',
        'soldValue': 0,
        'soldValueSinceStart': 0,
        'soldVolume': 0,
        'soldVolumeSinceStart': 0,
        'targetDate': '2024-10-10',
        'version': 1.1,
        'volume': 200,
    },
    {
        'cost': 20000,
        'dps': 0,
        'investment_yield': 81000000,
        'lastOpenedPositionDatetime': '2024-10-09T10:10:10+00:00',
        'securityEnigmaId': '394',
        'soldValue': 0,
        'soldValueSinceStart': 0,
        'soldVolume': 0,
        'soldVolumeSinceStart': 0,
        'targetDate': '2024-10-13',
        'version': 1.1,
        'volume': 200,
    },
]

snapshots[
    'TestSecurityAnalyzer.test_securityExists_securityAnalyzerCalledWithoutPreviousSnapshot_snapshotSavedCorrectly 1'
] = {
    'cost': 4000.0,
    'dps': 0,
    'investment_yield': 0,
    'lastOpenedPositionDatetime': '2024-10-01T10:10:10+00:00',
    'rehydratedAt': '2024-10-10T10:10:10+00:00',
    'securityEnigmaId': '9089',
    'soldValue': 10000,
    'soldValueSinceStart': 10000,
    'soldVolume': 100,
    'soldVolumeSinceStart': 100,
    'targetDate': '2024-10-10',
    'version': 1.1,
    'volume': 40,
}

snapshots[
    'TestSecurityAnalyzer.test_securityExists_securityAnalyzerCalledWithoutPreviousSnapshot_snapshotSavedCorrectly2 1'
] = {
    'cost': 10000.0,
    'dps': 100000.0,
    'investment_yield': 0,
    'lastOpenedPositionDatetime': '2024-10-01T10:10:10+00:00',
    'rehydratedAt': '2024-10-10T10:10:10+00:00',
    'securityEnigmaId': 'an_id_is_here',
    'soldValue': 10000,
    'soldValueSinceStart': 10000,
    'soldVolume': 100,
    'soldVolumeSinceStart': 100,
    'targetDate': '2024-10-10',
    'version': 1.1,
    'volume': 100,
}

snapshots[
    'TestSecurityAnalyzer.test_snapshotExists_securityAnalyzerCalled_newDataCalculatedCorrectly 1'
] = [
    {
        'cost': 4000.0,
        'dps': 0,
        'investment_yield': 0,
        'lastOpenedPositionDatetime': '2024-10-01T10:10:10+00:00',
        'rehydratedAt': '2024-10-09T10:10:10+00:00',
        'securityEnigmaId': '9089',
        'soldValue': 10000,
        'soldValueSinceStart': 10000,
        'soldVolume': 100,
        'soldVolumeSinceStart': 100,
        'targetDate': '2024-10-10',
        'version': 1.1,
        'volume': 40,
    },
    {
        'cost': 24000.0,
        'dps': 0,
        'investment_yield': 0,
        'lastOpenedPositionDatetime': '2024-10-01T10:10:10+00:00',
        'rehydratedAt': '2024-10-14T10:10:10+00:00',
        'securityEnigmaId': '9089',
        'soldValue': 10000,
        'soldValueSinceStart': 10000,
        'soldVolume': 100,
        'soldVolumeSinceStart': 100,
        'targetDate': '2024-10-15',
        'version': 1.1,
        'volume': 240,
    },
]
