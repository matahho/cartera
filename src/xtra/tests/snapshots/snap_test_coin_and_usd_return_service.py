# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import GenericRepr, Snapshot


snapshots = Snapshot()

snapshots[
    'TestCoinAndUSDReturnService.test_someCachedCoinAndUSDDataExists_returnServiceIsCalledWithSameStartAndEndDates_noDataIsReturned 1'
] = {}

snapshots[
    'TestCoinAndUSDReturnService.test_someCachedCoinAndUSDDataExists_returnServiceIsCalled_returnDataIsReturned 1'
] = {
    GenericRepr('datetime.date(2020, 1, 10)'): GenericRepr(
        'CoinAndUSDReturnData(date=datetime.date(2020, 1, 10), free_usd_return=0.09, nima_usd_return=0.1125, bahar_azadi_coin_return=0.012)'
    ),
    GenericRepr('datetime.date(2020, 1, 11)'): GenericRepr(
        'CoinAndUSDReturnData(date=datetime.date(2020, 1, 11), free_usd_return=0.1, nima_usd_return=0.125, bahar_azadi_coin_return=0.013333333333333334)'
    ),
    GenericRepr('datetime.date(2020, 1, 12)'): GenericRepr(
        'CoinAndUSDReturnData(date=datetime.date(2020, 1, 12), free_usd_return=0.11, nima_usd_return=0.1375, bahar_azadi_coin_return=0.014666666666666666)'
    ),
    GenericRepr('datetime.date(2020, 1, 13)'): GenericRepr(
        'CoinAndUSDReturnData(date=datetime.date(2020, 1, 13), free_usd_return=0.12, nima_usd_return=0.15, bahar_azadi_coin_return=0.016)'
    ),
    GenericRepr('datetime.date(2020, 1, 14)'): GenericRepr(
        'CoinAndUSDReturnData(date=datetime.date(2020, 1, 14), free_usd_return=0.13, nima_usd_return=0.1625, bahar_azadi_coin_return=0.017333333333333333)'
    ),
    GenericRepr('datetime.date(2020, 1, 15)'): GenericRepr(
        'CoinAndUSDReturnData(date=datetime.date(2020, 1, 15), free_usd_return=0.14, nima_usd_return=0.175, bahar_azadi_coin_return=0.018666666666666668)'
    ),
    GenericRepr('datetime.date(2020, 1, 16)'): GenericRepr(
        'CoinAndUSDReturnData(date=datetime.date(2020, 1, 16), free_usd_return=0.15, nima_usd_return=0.1875, bahar_azadi_coin_return=0.02)'
    ),
    GenericRepr('datetime.date(2020, 1, 17)'): GenericRepr(
        'CoinAndUSDReturnData(date=datetime.date(2020, 1, 17), free_usd_return=0.16, nima_usd_return=0.2, bahar_azadi_coin_return=0.021333333333333333)'
    ),
    GenericRepr('datetime.date(2020, 1, 18)'): GenericRepr(
        'CoinAndUSDReturnData(date=datetime.date(2020, 1, 18), free_usd_return=0.17, nima_usd_return=0.2125, bahar_azadi_coin_return=0.02266666666666667)'
    ),
    GenericRepr('datetime.date(2020, 1, 19)'): GenericRepr(
        'CoinAndUSDReturnData(date=datetime.date(2020, 1, 19), free_usd_return=0.18, nima_usd_return=0.225, bahar_azadi_coin_return=0.024)'
    ),
    GenericRepr('datetime.date(2020, 1, 20)'): GenericRepr(
        'CoinAndUSDReturnData(date=datetime.date(2020, 1, 20), free_usd_return=0.19, nima_usd_return=0.2375, bahar_azadi_coin_return=0.025333333333333333)'
    ),
    GenericRepr('datetime.date(2020, 1, 21)'): GenericRepr(
        'CoinAndUSDReturnData(date=datetime.date(2020, 1, 21), free_usd_return=0.2, nima_usd_return=0.25, bahar_azadi_coin_return=0.02666666666666667)'
    ),
    GenericRepr('datetime.date(2020, 1, 22)'): GenericRepr(
        'CoinAndUSDReturnData(date=datetime.date(2020, 1, 22), free_usd_return=0.21, nima_usd_return=0.2625, bahar_azadi_coin_return=0.028)'
    ),
    GenericRepr('datetime.date(2020, 1, 23)'): GenericRepr(
        'CoinAndUSDReturnData(date=datetime.date(2020, 1, 23), free_usd_return=0.22, nima_usd_return=0.275, bahar_azadi_coin_return=0.029333333333333333)'
    ),
    GenericRepr('datetime.date(2020, 1, 24)'): GenericRepr(
        'CoinAndUSDReturnData(date=datetime.date(2020, 1, 24), free_usd_return=0.23, nima_usd_return=0.2875, bahar_azadi_coin_return=0.030666666666666665)'
    ),
    GenericRepr('datetime.date(2020, 1, 25)'): GenericRepr(
        'CoinAndUSDReturnData(date=datetime.date(2020, 1, 25), free_usd_return=0.24, nima_usd_return=0.3, bahar_azadi_coin_return=0.032)'
    ),
    GenericRepr('datetime.date(2020, 1, 26)'): GenericRepr(
        'CoinAndUSDReturnData(date=datetime.date(2020, 1, 26), free_usd_return=0.25, nima_usd_return=0.3125, bahar_azadi_coin_return=0.03333333333333333)'
    ),
    GenericRepr('datetime.date(2020, 1, 27)'): GenericRepr(
        'CoinAndUSDReturnData(date=datetime.date(2020, 1, 27), free_usd_return=0.26, nima_usd_return=0.325, bahar_azadi_coin_return=0.034666666666666665)'
    ),
    GenericRepr('datetime.date(2020, 1, 28)'): GenericRepr(
        'CoinAndUSDReturnData(date=datetime.date(2020, 1, 28), free_usd_return=0.27, nima_usd_return=0.3375, bahar_azadi_coin_return=0.036)'
    ),
    GenericRepr('datetime.date(2020, 1, 29)'): GenericRepr(
        'CoinAndUSDReturnData(date=datetime.date(2020, 1, 29), free_usd_return=0.28, nima_usd_return=0.35, bahar_azadi_coin_return=0.037333333333333336)'
    ),
    GenericRepr('datetime.date(2020, 1, 30)'): GenericRepr(
        'CoinAndUSDReturnData(date=datetime.date(2020, 1, 30), free_usd_return=0.29, nima_usd_return=0.3625, bahar_azadi_coin_return=0.03866666666666667)'
    ),
    GenericRepr('datetime.date(2020, 1, 31)'): GenericRepr(
        'CoinAndUSDReturnData(date=datetime.date(2020, 1, 31), free_usd_return=0.3, nima_usd_return=0.375, bahar_azadi_coin_return=0.04)'
    ),
    GenericRepr('datetime.date(2020, 2, 1)'): GenericRepr(
        'CoinAndUSDReturnData(date=datetime.date(2020, 2, 1), free_usd_return=0.31, nima_usd_return=0.3875, bahar_azadi_coin_return=0.04133333333333333)'
    ),
}
