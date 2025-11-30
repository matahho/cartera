# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import GenericRepr, Snapshot


snapshots = Snapshot()

snapshots[
    'TestPortfolioStatisticsTasks.test_portfolioWithMultipleCashFlowActionsExists_statisticsCalculated_averageCapitalCalculatedCorrectly 1'
] = {
    GenericRepr('datetime.date(2023, 1, 1)'): 100000,
    GenericRepr('datetime.date(2023, 1, 2)'): 600000,
    GenericRepr('datetime.date(2023, 1, 3)'): 766666,
    GenericRepr('datetime.date(2023, 1, 4)'): 850000,
    GenericRepr('datetime.date(2023, 1, 5)'): 900000,
    GenericRepr('datetime.date(2023, 1, 6)'): 850000,
    GenericRepr('datetime.date(2023, 1, 7)'): 814285,
    GenericRepr('datetime.date(2023, 1, 8)'): 787500,
    GenericRepr('datetime.date(2023, 1, 9)'): 766666,
    GenericRepr('datetime.date(2023, 1, 10)'): 750000,
    GenericRepr('datetime.date(2023, 1, 11)'): 736363,
    GenericRepr('datetime.date(2023, 1, 12)'): 725000,
}

snapshots['TestPortfolioStatisticsTasks.test_temp_populateAverageCapital 1'] = {
    GenericRepr('datetime.date(2023, 1, 1)'): 100000,
    GenericRepr('datetime.date(2023, 1, 2)'): 600000,
    GenericRepr('datetime.date(2023, 1, 3)'): 766666,
    GenericRepr('datetime.date(2023, 1, 4)'): 850000,
    GenericRepr('datetime.date(2023, 1, 5)'): 900000,
    GenericRepr('datetime.date(2023, 1, 6)'): 850000,
    GenericRepr('datetime.date(2023, 1, 7)'): 814285,
    GenericRepr('datetime.date(2023, 1, 8)'): 787500,
    GenericRepr('datetime.date(2023, 1, 9)'): 766666,
    GenericRepr('datetime.date(2023, 1, 10)'): 750000,
    GenericRepr('datetime.date(2023, 1, 11)'): 736363,
    GenericRepr('datetime.date(2023, 1, 12)'): 725000,
}
