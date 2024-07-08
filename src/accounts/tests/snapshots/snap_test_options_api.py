# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestPortfolioManagerOptionPerformanceAPI.test_portfolioManagerNetZeroOptionExists_listOptions_emptyResponseReturned 1'
] = b'[{"id":"9029","name":"pullout-stock","symbol":"\xd8\xb6unluck","option_type":"call","volume":0,"cost":0,"cost_per_share":0,"value":0,"position":"long","children":[{"id":"9029","name":"pullout-stock","symbol":"\xd8\xb6unluck","option_type":"call","volume":-2000,"cost":-4000000,"cost_per_share":2000.0,"value":-4000000,"position":"short","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd400","name":"porfto0"}},{"id":"9029","name":"pullout-stock","symbol":"\xd8\xb6unluck","option_type":"call","volume":2000,"cost":4000000,"cost_per_share":2000.0,"value":4000000,"position":"long","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}}],"close_price":2000,"yesterday_price":2000}]'

snapshots[
    'TestPortfolioManagerOptionPerformanceAPI.test_portfolioManagerOwningMultipleOptions_optionListAPICalled_allOK 1'
] = b'[{"id":"9089","name":"putin-stock","symbol":"\xd8\xb7unluck","option_type":"put","volume":4000,"cost":8000000,"cost_per_share":2000,"value":727120000,"position":"long","children":[{"id":"9089","name":"putin-stock","symbol":"\xd8\xb7unluck","option_type":"put","volume":2000,"cost":4000000,"cost_per_share":2000.0,"value":363560000,"position":"long","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd400","name":"porfto0"}},{"id":"9089","name":"putin-stock","symbol":"\xd8\xb7unluck","option_type":"put","volume":2000,"cost":4000000,"cost_per_share":2000.0,"value":363560000,"position":"long","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}}],"close_price":181780,"yesterday_price":181780},{"id":"9029","name":"pullout-stock","symbol":"\xd8\xb6unluck","option_type":"call","volume":2000,"cost":6200000,"cost_per_share":3100,"value":361160000,"position":"long","children":[{"id":"9029","name":"pullout-stock","symbol":"\xd8\xb6unluck","option_type":"call","volume":2000,"cost":4000000,"cost_per_share":2000.0,"value":361160000,"position":"long","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd400","name":"porfto0"}},{"id":"9029","name":"pullout-stock","symbol":"\xd8\xb6unluck","option_type":"call","volume":-2000,"cost":-1800000,"cost_per_share":900.0,"value":-361160000,"position":"short","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}},{"id":"9029","name":"pullout-stock","symbol":"\xd8\xb6unluck","option_type":"call","volume":2000,"cost":4000000,"cost_per_share":2000.0,"value":361160000,"position":"long","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd402","name":"porfto2"}}],"close_price":180580,"yesterday_price":180580}]'

snapshots[
    'TestPortfolioManagerOptionPerformanceAPI.test_portfolioManagerWithMultipleOptionsExists_listOptionsWithDate_allOK 1'
] = b'[{"id":"9029","name":"pullout-stock","symbol":"\xd8\xb6unluck","option_type":"call","volume":2000,"cost":4000000,"cost_per_share":2000,"value":4000000,"position":"long","children":[{"id":"9029","name":"pullout-stock","symbol":"\xd8\xb6unluck","option_type":"call","volume":2000,"cost":4000000,"cost_per_share":2000.0,"value":4000000,"position":"long","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff","name":"porfto"}}],"close_price":2000,"yesterday_price":2000}]'

snapshots[
    'TestPortfolioManagerOptionPerformanceAPI.test_portfolioMangerWithMultipleActionsOnMultipleSecurities_listOptionsForADate_correctClosePricedReturned 1'
] = b'[{"id":"9029","name":"pullout-stock","symbol":"\xd8\xb6unluck","option_type":"call","volume":2000,"cost":4000000,"cost_per_share":2000,"value":54000000,"position":"long","children":[{"id":"9029","name":"pullout-stock","symbol":"\xd8\xb6unluck","option_type":"call","volume":2000,"cost":4000000,"cost_per_share":2000.0,"value":54000000,"position":"long","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff","name":"porfto"}}],"close_price":27000,"yesterday_price":26000}]'
