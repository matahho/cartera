# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestPortfolioSummaryAPI.test_aUserWithSomePortfoliosExists_userPortfoliosAPICalled_emptylistReturned 1'
] = []

snapshots[
    'TestPortfolioSummaryAPI.test_aUserWithSomePortfoliosExists_userPortfoliosAPICalled_listOfPortfoliosReturned 1'
] = [
    {'name': 'porfto4', 'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd404'},
    {'name': 'porfto3', 'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd403'},
    {'name': 'porfto2', 'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd402'},
    {'name': 'porfto1', 'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401'},
    {'name': 'porfto0', 'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd400'},
]

snapshots[
    'TestPortfolioSummaryAPI.test_portfolioWithNoSecurities_portfolioSecuritiesAPICalled_emptylistReturned 1'
] = {
    'aum': 2000000.0,
    'name': 'porfto',
    'securities': [
        {'id': '6985', 'symbol': 'das', 'value': 1000000, 'volume': 1000},
        {'id': '6986', 'symbol': 'dast', 'value': 1000000, 'volume': 1000},
    ],
}

snapshots[
    'TestPortfolioSummaryAPI.test_portfolioWithSomeSecurities_portfolioSecuritiesAPICalled_listofSecuritiesReturned 1'
] = {
    'aum': 8000000.0,
    'name': 'porfto',
    'securities': [
        {'id': 'I_have_0_dogs', 'symbol': 'sec-0', 'value': 4000000, 'volume': 4000},
        {'id': 'I_have_1_dogs', 'symbol': 'sec-1', 'value': 4000000, 'volume': 4000},
    ],
}
