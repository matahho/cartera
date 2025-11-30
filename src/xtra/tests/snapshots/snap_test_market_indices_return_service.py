# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import GenericRepr, Snapshot


snapshots = Snapshot()

snapshots[
    'TestMarketIndicesReturnService.test_someCachedMarketIndicesExists_marketReturnServiceIsCalledWithSameStartAndEndDates_noDataIsReturned 1'
] = {}

snapshots[
    'TestMarketIndicesReturnService.test_someCachedMarketIndicesExists_marketReturnServiceIsCalled_returnDataIsReturned 1'
] = {
    GenericRepr('datetime.date(2020, 1, 10)'): GenericRepr(
        'AllMarketIndicesReturnData(date=datetime.date(2020, 1, 10), overall_index_return=0.08181818181818182, equal_weighted_index_return=0.075, free_float_indicator_return=0.06923076923076923, no_duplicate_indicator_return=0.06428571428571428, enigma_indicator_return=0.06)'
    ),
    GenericRepr('datetime.date(2020, 1, 11)'): GenericRepr(
        'AllMarketIndicesReturnData(date=datetime.date(2020, 1, 11), overall_index_return=0.09090909090909091, equal_weighted_index_return=0.08333333333333333, free_float_indicator_return=0.07692307692307693, no_duplicate_indicator_return=0.07142857142857142, enigma_indicator_return=0.06666666666666667)'
    ),
    GenericRepr('datetime.date(2020, 1, 12)'): GenericRepr(
        'AllMarketIndicesReturnData(date=datetime.date(2020, 1, 12), overall_index_return=0.1, equal_weighted_index_return=0.09166666666666666, free_float_indicator_return=0.08461538461538462, no_duplicate_indicator_return=0.07857142857142857, enigma_indicator_return=0.07333333333333333)'
    ),
    GenericRepr('datetime.date(2020, 1, 13)'): GenericRepr(
        'AllMarketIndicesReturnData(date=datetime.date(2020, 1, 13), overall_index_return=0.10909090909090909, equal_weighted_index_return=0.1, free_float_indicator_return=0.09230769230769231, no_duplicate_indicator_return=0.08571428571428572, enigma_indicator_return=0.08)'
    ),
    GenericRepr('datetime.date(2020, 1, 14)'): GenericRepr(
        'AllMarketIndicesReturnData(date=datetime.date(2020, 1, 14), overall_index_return=0.11818181818181818, equal_weighted_index_return=0.10833333333333334, free_float_indicator_return=0.1, no_duplicate_indicator_return=0.09285714285714286, enigma_indicator_return=0.08666666666666667)'
    ),
    GenericRepr('datetime.date(2020, 1, 15)'): GenericRepr(
        'AllMarketIndicesReturnData(date=datetime.date(2020, 1, 15), overall_index_return=0.12727272727272726, equal_weighted_index_return=0.11666666666666667, free_float_indicator_return=0.1076923076923077, no_duplicate_indicator_return=0.1, enigma_indicator_return=0.09333333333333334)'
    ),
    GenericRepr('datetime.date(2020, 1, 16)'): GenericRepr(
        'AllMarketIndicesReturnData(date=datetime.date(2020, 1, 16), overall_index_return=0.13636363636363635, equal_weighted_index_return=0.125, free_float_indicator_return=0.11538461538461539, no_duplicate_indicator_return=0.10714285714285714, enigma_indicator_return=0.1)'
    ),
    GenericRepr('datetime.date(2020, 1, 17)'): GenericRepr(
        'AllMarketIndicesReturnData(date=datetime.date(2020, 1, 17), overall_index_return=0.14545454545454545, equal_weighted_index_return=0.13333333333333333, free_float_indicator_return=0.12307692307692308, no_duplicate_indicator_return=0.11428571428571428, enigma_indicator_return=0.10666666666666667)'
    ),
    GenericRepr('datetime.date(2020, 1, 18)'): GenericRepr(
        'AllMarketIndicesReturnData(date=datetime.date(2020, 1, 18), overall_index_return=0.15454545454545454, equal_weighted_index_return=0.14166666666666666, free_float_indicator_return=0.13076923076923078, no_duplicate_indicator_return=0.12142857142857143, enigma_indicator_return=0.11333333333333333)'
    ),
    GenericRepr('datetime.date(2020, 1, 19)'): GenericRepr(
        'AllMarketIndicesReturnData(date=datetime.date(2020, 1, 19), overall_index_return=0.16363636363636364, equal_weighted_index_return=0.15, free_float_indicator_return=0.13846153846153847, no_duplicate_indicator_return=0.12857142857142856, enigma_indicator_return=0.12)'
    ),
    GenericRepr('datetime.date(2020, 1, 20)'): GenericRepr(
        'AllMarketIndicesReturnData(date=datetime.date(2020, 1, 20), overall_index_return=0.17272727272727273, equal_weighted_index_return=0.15833333333333333, free_float_indicator_return=0.14615384615384616, no_duplicate_indicator_return=0.1357142857142857, enigma_indicator_return=0.12666666666666668)'
    ),
    GenericRepr('datetime.date(2020, 1, 21)'): GenericRepr(
        'AllMarketIndicesReturnData(date=datetime.date(2020, 1, 21), overall_index_return=0.18181818181818182, equal_weighted_index_return=0.16666666666666666, free_float_indicator_return=0.15384615384615385, no_duplicate_indicator_return=0.14285714285714285, enigma_indicator_return=0.13333333333333333)'
    ),
    GenericRepr('datetime.date(2020, 1, 22)'): GenericRepr(
        'AllMarketIndicesReturnData(date=datetime.date(2020, 1, 22), overall_index_return=0.19090909090909092, equal_weighted_index_return=0.175, free_float_indicator_return=0.16153846153846155, no_duplicate_indicator_return=0.15, enigma_indicator_return=0.14)'
    ),
    GenericRepr('datetime.date(2020, 1, 23)'): GenericRepr(
        'AllMarketIndicesReturnData(date=datetime.date(2020, 1, 23), overall_index_return=0.2, equal_weighted_index_return=0.18333333333333332, free_float_indicator_return=0.16923076923076924, no_duplicate_indicator_return=0.15714285714285714, enigma_indicator_return=0.14666666666666667)'
    ),
    GenericRepr('datetime.date(2020, 1, 24)'): GenericRepr(
        'AllMarketIndicesReturnData(date=datetime.date(2020, 1, 24), overall_index_return=0.20909090909090908, equal_weighted_index_return=0.19166666666666668, free_float_indicator_return=0.17692307692307693, no_duplicate_indicator_return=0.16428571428571428, enigma_indicator_return=0.15333333333333332)'
    ),
    GenericRepr('datetime.date(2020, 1, 25)'): GenericRepr(
        'AllMarketIndicesReturnData(date=datetime.date(2020, 1, 25), overall_index_return=0.21818181818181817, equal_weighted_index_return=0.2, free_float_indicator_return=0.18461538461538463, no_duplicate_indicator_return=0.17142857142857143, enigma_indicator_return=0.16)'
    ),
    GenericRepr('datetime.date(2020, 1, 26)'): GenericRepr(
        'AllMarketIndicesReturnData(date=datetime.date(2020, 1, 26), overall_index_return=0.22727272727272727, equal_weighted_index_return=0.20833333333333334, free_float_indicator_return=0.19230769230769232, no_duplicate_indicator_return=0.17857142857142858, enigma_indicator_return=0.16666666666666666)'
    ),
    GenericRepr('datetime.date(2020, 1, 27)'): GenericRepr(
        'AllMarketIndicesReturnData(date=datetime.date(2020, 1, 27), overall_index_return=0.23636363636363636, equal_weighted_index_return=0.21666666666666667, free_float_indicator_return=0.2, no_duplicate_indicator_return=0.18571428571428572, enigma_indicator_return=0.17333333333333334)'
    ),
    GenericRepr('datetime.date(2020, 1, 28)'): GenericRepr(
        'AllMarketIndicesReturnData(date=datetime.date(2020, 1, 28), overall_index_return=0.24545454545454545, equal_weighted_index_return=0.225, free_float_indicator_return=0.2076923076923077, no_duplicate_indicator_return=0.19285714285714287, enigma_indicator_return=0.18)'
    ),
    GenericRepr('datetime.date(2020, 1, 29)'): GenericRepr(
        'AllMarketIndicesReturnData(date=datetime.date(2020, 1, 29), overall_index_return=0.2545454545454545, equal_weighted_index_return=0.23333333333333334, free_float_indicator_return=0.2153846153846154, no_duplicate_indicator_return=0.2, enigma_indicator_return=0.18666666666666668)'
    ),
    GenericRepr('datetime.date(2020, 1, 30)'): GenericRepr(
        'AllMarketIndicesReturnData(date=datetime.date(2020, 1, 30), overall_index_return=0.2636363636363636, equal_weighted_index_return=0.24166666666666667, free_float_indicator_return=0.2230769230769231, no_duplicate_indicator_return=0.20714285714285716, enigma_indicator_return=0.19333333333333333)'
    ),
    GenericRepr('datetime.date(2020, 1, 31)'): GenericRepr(
        'AllMarketIndicesReturnData(date=datetime.date(2020, 1, 31), overall_index_return=0.2727272727272727, equal_weighted_index_return=0.25, free_float_indicator_return=0.23076923076923078, no_duplicate_indicator_return=0.21428571428571427, enigma_indicator_return=0.2)'
    ),
    GenericRepr('datetime.date(2020, 2, 1)'): GenericRepr(
        'AllMarketIndicesReturnData(date=datetime.date(2020, 2, 1), overall_index_return=0.2818181818181818, equal_weighted_index_return=0.25833333333333336, free_float_indicator_return=0.23846153846153847, no_duplicate_indicator_return=0.22142857142857142, enigma_indicator_return=0.20666666666666667)'
    ),
}
