# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestBrokerTradeImportRequestAPI.test_brokerTradeImportRequestExists_getAPICalled_correctResponseReturned 1'
] = {
    'apply_capital_raise': False,
    'apply_dps': False,
    'broker_id': 'f5cab324-665c-49a7-b4a5-6ba823982251',
    'created': '2024-01-01T12:12:12Z',
    'errors': [],
    'id': 'e29311a0-7040-404e-917c-d6338636a446',
    'import_file': 'http://testserver/http%3A/testserver/3bd675c8-5322-405c-b956-c61171f59eb3/mock_file_MKC438I.xlsx',
    'status': 'pending',
}

snapshots[
    'TestBrokerTradeImportRequestAPI.test_brokerTradeImportRequestWithErrorsExists_getAPICalled_errorsReturned 1'
] = {
    'apply_capital_raise': False,
    'apply_dps': False,
    'broker_id': 'f5cab324-665c-49a7-b4a5-6ba823982251',
    'created': '2024-01-01T12:12:12Z',
    'errors': [
        {'message': 'shit happened.', 'row': '1'},
        {'message': 'dafuq is this?!', 'row': '2'},
        {'message': 'Stupid Non Row Error.', 'row': None},
    ],
    'id': 'e29311a0-7040-404e-917c-d6338636a446',
    'import_file': 'http://testserver/http%3A/testserver/3bd675c8-5322-405c-b956-c61171f59eb3/mock_file_MKC438I.xlsx',
    'status': 'pending',
}

snapshots[
    'TestBrokerTradeImportRequestAPI.test_brokerTradeImportRequestsExists_deleteAPICalled_requestAndAllActionsDeleted 1'
] = b''

snapshots[
    'TestBrokerTradeImportRequestAPI.test_brokerTradeImportRequestsExists_listAPICalled_allListedWell 1'
] = [
    {
        'apply_capital_raise': False,
        'apply_dps': False,
        'broker_id': 'f5cab324-665c-49a7-b4a5-6ba823982251',
        'created': '2024-01-01T12:12:12Z',
        'id': 'e29311a0-7040-404e-917c-d6338636a446',
        'import_file': 'http://testserver/http%3A/testserver/3bd675c8-5322-405c-b956-c61171f59eb3/mock_file_MKC438I.xlsx',
        'status': 'pending',
    },
    {
        'apply_capital_raise': False,
        'apply_dps': True,
        'broker_id': 'f5cab324-665c-49a7-b4a5-6ba823982251',
        'created': '2023-01-01T12:12:12Z',
        'id': 'e29311a0-7040-404e-917c-d6338636a423',
        'import_file': 'http://testserver/http%3A/testserver/3bd675c8-5322-405c-b956-c61171f59e23/mock_file_MKC438I.xlsx',
        'status': 'success',
    },
]

snapshots[
    'TestBrokerTradeImportRequestAPI.test_noBrokerImportRequestExists_tryToCreateOneWithBrokerThatHasNoOMS_failedInAPILevel 1'
] = {'broker_id': ['Not Found.']}

snapshots[
    'TestBrokerTradeImportRequestAPI.test_noBrokerImportRequestExists_tryToCreateOne_createdCorrectly 1'
] = {
    'apply_capital_raise': False,
    'apply_dps': False,
    'broker_id': 'f5cab324-665c-49a7-b4a5-6ba823982251',
    'import_file': 'http://testserver/brokers-trade/f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff/sahra-file.xlsx',
    'status': 'pending',
}

snapshots[
    'TestBrokerTradeImportRequestAPI.test_noBrokerImportRequestExists_wrongBrokerIDIsCalled_properErrorRaised 1'
] = {'broker_id': ['“12233344445555566666677777777” is not a valid UUID.']}
