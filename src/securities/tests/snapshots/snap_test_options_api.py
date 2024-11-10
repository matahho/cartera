# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestOptionPerformanceAPI.test_portfolioNetZeroOptionExists_listPortfolioPerformance_emptyResponseReturned 1'
] = b'[{"id":"9029","name":"pullout-stock","symbol":"\xd8\xb6unluck","option_type":"call","volume":0,"cost":0,"cost_per_share":0,"value":0,"position":"long","strike_price":1100,"expiration_date":"2024-01-01","underlying_asset":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"close_price":2000}]'

snapshots[
    'TestOptionPerformanceAPI.test_portfolioOwningMultipleOptions_optionListAPICalled_allOK 1'
] = b'[{"id":"9089","name":"putin-stock","symbol":"\xd8\xb7unluck","option_type":"put","volume":4000,"cost":8000000,"cost_per_share":2000.0,"value":727120000,"position":"long","strike_price":900,"expiration_date":"2024-01-01","underlying_asset":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"close_price":181780},{"id":"9029","name":"pullout-stock","symbol":"\xd8\xb6unluck","option_type":"call","volume":2000,"cost":4000000,"cost_per_share":2000.0,"value":361160000,"position":"long","strike_price":1100,"expiration_date":"2024-01-01","underlying_asset":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"close_price":180580}]'

snapshots[
    'TestOptionPerformanceAPI.test_portfolioWithMultipleActionsOnMultipleSecurities_getPortfolioPerformanceByDate_correctClosePricedReturned 1'
] = b'[{"id":"9029","name":"pullout-stock","symbol":"\xd8\xb6unluck","option_type":"call","volume":2000,"cost":4000000,"cost_per_share":2000.0,"value":54000000,"position":"long","strike_price":1100,"expiration_date":"2024-01-01","underlying_asset":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"close_price":27000}]'

snapshots[
    'TestOptionPerformanceAPI.test_portfolioWithMultipleOptionsExists_listPortfolioPerformanceWithDate_allOK 1'
] = b'[{"id":"9029","name":"pullout-stock","symbol":"\xd8\xb6unluck","option_type":"call","volume":2000,"cost":4000000,"cost_per_share":2000.0,"value":4000000,"position":"long","strike_price":1100,"expiration_date":"2024-01-01","underlying_asset":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"close_price":2000}]'
