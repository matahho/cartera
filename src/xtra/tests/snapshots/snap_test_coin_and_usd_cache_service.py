# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import GenericRepr, Snapshot


snapshots = Snapshot()

snapshots[
    'TestCoinAndUSDCacheService.test_unsortedCoinAndUSDDataArrive_convertToMappedDataIsCalled_mappedDataIsReturned 1'
] = {
    GenericRepr('datetime.date(2001, 3, 24)'): GenericRepr(
        'CoinAndUSDData(date=datetime.date(2001, 3, 24), free_usd=8020.0, nima_usd=None, bahar_azadi_coin=None)'
    ),
    GenericRepr('datetime.date(2001, 3, 26)'): GenericRepr(
        'CoinAndUSDData(date=datetime.date(2001, 3, 26), free_usd=8050.0, nima_usd=None, bahar_azadi_coin=None)'
    ),
    GenericRepr('datetime.date(2001, 3, 27)'): GenericRepr(
        'CoinAndUSDData(date=datetime.date(2001, 3, 27), free_usd=8040.0, nima_usd=None, bahar_azadi_coin=None)'
    ),
}
