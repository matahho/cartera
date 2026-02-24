# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestSecurityAnalyzer.test_securityExists_securityAnalyzerCalledWithoutPreviousSnapshot_snapshotSavedCorrectly 1'
] = {
    'bought_value_since_first_action': 20000,
    'bought_volume_since_first_action': 200,
    'cost': 4000.0,
    'dps': 0,
    'dps_since_first_action': 0,
    'investment_yield': 0,
    'investment_yield_since_first_action': 0,
    'rehydrated_at': '2024-10-10T10:10:10+00:00',
    'security_enigma_id': '9089',
    'sold_cost': 0,
    'sold_cost_since_first_action': 0,
    'sold_value': 10000,
    'sold_value_since_first_action': 10000,
    'sold_volume': 100,
    'sold_volume_since_first_action': 100,
    'target_date': '2024-10-10',
    'total_non_tradable_volume': 0,
    'total_spent_since_first_action': 20000,
    'total_tradable_volume': 40,
    'total_volume': 40,
    'version': 2,
}

snapshots[
    'TestSecurityAnalyzer.test_securityExists_securityAnalyzerCalledWithoutPreviousSnapshot_snapshotSavedCorrectly2 1'
] = {
    'bought_value_since_first_action': 20000,
    'bought_volume_since_first_action': 200,
    'cost': 10000.0,
    'dps': 100000.0,
    'dps_since_first_action': 100000.0,
    'investment_yield': 0,
    'investment_yield_since_first_action': 0,
    'rehydrated_at': '2024-10-10T10:10:10+00:00',
    'security_enigma_id': 'an_id_is_here',
    'sold_cost': 10000.0,
    'sold_cost_since_first_action': 10000.0,
    'sold_value': 10000,
    'sold_value_since_first_action': 10000,
    'sold_volume': 100,
    'sold_volume_since_first_action': 100,
    'target_date': '2024-10-10',
    'total_non_tradable_volume': 0,
    'total_spent_since_first_action': 20000,
    'total_tradable_volume': 100,
    'total_volume': 100,
    'version': 2,
}

snapshots[
    'TestSecurityAnalyzer.test_snapshotExists_securityAnalyzerCalled_newDataCalculatedCorrectly 1'
] = [
    {
        'bought_value_since_first_action': 20000,
        'bought_volume_since_first_action': 200,
        'cost': 4000.0,
        'dps': 0,
        'dps_since_first_action': 0,
        'investment_yield': 0,
        'investment_yield_since_first_action': 0,
        'rehydrated_at': '2024-10-10T10:10:10+00:00',
        'security_enigma_id': '9089',
        'sold_cost': 0,
        'sold_cost_since_first_action': 0,
        'sold_value': 10000,
        'sold_value_since_first_action': 10000,
        'sold_volume': 100,
        'sold_volume_since_first_action': 100,
        'target_date': '2024-10-10',
        'total_non_tradable_volume': 0,
        'total_spent_since_first_action': 20000,
        'total_tradable_volume': 40,
        'total_volume': 40,
        'version': 2,
    },
    {
        'bought_value_since_first_action': 40000,
        'bought_volume_since_first_action': 400,
        'cost': 24000.0,
        'dps': 0,
        'dps_since_first_action': 0,
        'investment_yield': 0,
        'investment_yield_since_first_action': 0,
        'rehydrated_at': '2024-10-14T10:10:10+00:00',
        'security_enigma_id': '9089',
        'sold_cost': 0,
        'sold_cost_since_first_action': 0,
        'sold_value': 10000,
        'sold_value_since_first_action': 10000,
        'sold_volume': 100,
        'sold_volume_since_first_action': 100,
        'target_date': '2024-10-15',
        'total_non_tradable_volume': 0,
        'total_spent_since_first_action': 40000,
        'total_tradable_volume': 240,
        'total_volume': 240,
        'version': 2,
    },
]
