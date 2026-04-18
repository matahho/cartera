# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestPortfolioPreferencesAPI.test_portfolioExists_preferencesCreateAPICalledWithBrokerUUIDPassedAsNone_errorReturned 1'
] = b'{"default_broker_id":["This field may not be null."]}'

snapshots[
    'TestPortfolioPreferencesAPI.test_portfolioExists_preferencesCreateAPICalledWithInvalidBrokerUUID_prefrencesCreated 1'
] = b'{"default_broker_id":["Not Found."]}'

snapshots[
    'TestPortfolioPreferencesAPI.test_portfolioExists_preferencesCreateAPICalledWithoutPassingBrokerUUID_errorReturned 1'
] = b'{"default_broker_id":["This field is required."]}'

snapshots[
    'TestPortfolioPreferencesAPI.test_portfolioExists_preferencesCreateAPICalled_prefrencesCreated 1'
] = b'{"interest_rate":0.69,"return_rate_formula":"mwrr","default_broker_id":"55f1362a-4ab9-4121-9b6b-8c515fe71810"}'

snapshots[
    'TestPortfolioPreferencesAPI.test_portfolioWithNoPreferencesExists_preferencesGETAPICalled_defaultPreferencesReturned 1'
] = b'{"interest_rate":0.25,"return_rate_formula":"mwrr","default_broker_id":"f5cab324-665c-49a7-b4a5-6ba823982251"}'

snapshots[
    'TestPortfolioPreferencesAPI.test_portfolioWithPreferencesExists_preferencesCreateAPICalledAgain_newPreferencesCreated 1'
] = b'{"interest_rate":0.7,"return_rate_formula":"mwrr","default_broker_id":"55f1362a-4ab9-4121-9b6b-8c515fe71810"}'

snapshots[
    'TestPortfolioPreferencesAPI.test_portfolioWithSinglePreferencesExists_preferencesGetAPICalled_correctPreferencesReturned 1'
] = b'{"interest_rate":0.12,"return_rate_formula":"mwrr","default_broker_id":"f5cab324-665c-49a7-b4a5-6ba823982251"}'
