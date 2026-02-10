# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import GenericRepr, Snapshot


snapshots = Snapshot()

snapshots[
    'TestPortfolioStatisticsTasks.test_portfolioWithMultipleCashFlowActionsExists_statisticsCalculated_averageCapitalCalculatedCorrectly 1'
] = {
    GenericRepr('datetime.date(2023, 1, 1)'): 298241,
    GenericRepr('datetime.date(2023, 1, 2)'): 798241,
    GenericRepr('datetime.date(2023, 1, 3)'): 964908,
    GenericRepr('datetime.date(2023, 1, 4)'): 1048241,
    GenericRepr('datetime.date(2023, 1, 5)'): 1096258,
    GenericRepr('datetime.date(2023, 1, 6)'): 1044936,
    GenericRepr('datetime.date(2023, 1, 7)'): 1008278,
    GenericRepr('datetime.date(2023, 1, 8)'): 980784,
    GenericRepr('datetime.date(2023, 1, 9)'): 959400,
    GenericRepr('datetime.date(2023, 1, 10)'): 942293,
    GenericRepr('datetime.date(2023, 1, 11)'): 928296,
    GenericRepr('datetime.date(2023, 1, 12)'): 916632,
}

snapshots['TestPortfolioStatisticsTasks.test_temp_populateAverageCapital 1'] = {
    GenericRepr('datetime.date(2023, 1, 1)'): 100000,
    GenericRepr('datetime.date(2023, 1, 2)'): 600000,
    GenericRepr('datetime.date(2023, 1, 3)'): 766667,
    GenericRepr('datetime.date(2023, 1, 4)'): 850000,
    GenericRepr('datetime.date(2023, 1, 5)'): 900000,
    GenericRepr('datetime.date(2023, 1, 6)'): 850000,
    GenericRepr('datetime.date(2023, 1, 7)'): 814286,
    GenericRepr('datetime.date(2023, 1, 8)'): 787500,
    GenericRepr('datetime.date(2023, 1, 9)'): 766667,
    GenericRepr('datetime.date(2023, 1, 10)'): 750000,
    GenericRepr('datetime.date(2023, 1, 11)'): 736364,
    GenericRepr('datetime.date(2023, 1, 12)'): 725000,
}
