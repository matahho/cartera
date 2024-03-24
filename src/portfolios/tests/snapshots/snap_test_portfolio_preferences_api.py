# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestPortfolioPreferencesAPI.test_portfolioExists_preferencesCreateAPICalled_prefrencesCreated 1'
] = b'{"stock_sale_commission_rate":0.69,"interest_rate":0.264,"return_rate_formula":"mwrr"}'

snapshots[
    'TestPortfolioPreferencesAPI.test_portfolioWithNoPreferencesExists_preferencesGETAPICalled_defaultPreferencesReturned 1'
] = b'{"stock_sale_commission_rate":0.0088,"interest_rate":0.264,"return_rate_formula":"mwrr"}'

snapshots[
    'TestPortfolioPreferencesAPI.test_portfolioWithPreferencesExists_preferencesCreateAPICalledAgain_newPreferencesCreated 1'
] = b'{"stock_sale_commission_rate":0.7,"interest_rate":0.264,"return_rate_formula":"mwrr"}'

snapshots[
    'TestPortfolioPreferencesAPI.test_portfolioWithSinglePreferencesExists_preferencesGetAPICalled_correctPreferencesReturned 1'
] = b'{"stock_sale_commission_rate":0.12,"interest_rate":0.264,"return_rate_formula":"mwrr"}'
