# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import GenericRepr, Snapshot


snapshots = Snapshot()

snapshots[
    'TestFullMarketDataCacheService.test_unsortedAllMarketDataArrive_convertToMappedDataIsCalled_mappedDataIsReturned 1'
] = {
    GenericRepr('datetime.date(2008, 12, 8)'): GenericRepr(
        'AllMarketIndicesData(date=datetime.date(2008, 12, 8), overall_index=9089, equal_weighted_index=None, free_float_indicator=None, no_duplicate_indicator=None, enigma_indicator=None)'
    ),
    GenericRepr('datetime.date(2008, 12, 10)'): GenericRepr(
        'AllMarketIndicesData(date=datetime.date(2008, 12, 10), overall_index=9023, equal_weighted_index=None, free_float_indicator=None, no_duplicate_indicator=None, enigma_indicator=None)'
    ),
    GenericRepr('datetime.date(2008, 12, 13)'): GenericRepr(
        'AllMarketIndicesData(date=datetime.date(2008, 12, 13), overall_index=8973, equal_weighted_index=None, free_float_indicator=None, no_duplicate_indicator=None, enigma_indicator=None)'
    ),
    GenericRepr('datetime.date(2008, 12, 14)'): GenericRepr(
        'AllMarketIndicesData(date=datetime.date(2008, 12, 14), overall_index=8907, equal_weighted_index=None, free_float_indicator=None, no_duplicate_indicator=None, enigma_indicator=None)'
    ),
}
