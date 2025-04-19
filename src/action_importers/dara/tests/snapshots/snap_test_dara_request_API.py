# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestDaraImportRequestAPI.test_daraRequestExists_deleteAPICalled_requestAndAllActionsDeleted 1'
] = b''

snapshots[
    'TestDaraImportRequestAPI.test_daraRequestExists_getAPICalled_correctResponseReturned 1'
] = b'{"created":"2024-01-01T12:12:12Z","status":"pending","id":"e4c2ff2e-5a17-448f-aace-56062b7e93a5","import_file":"http://testserver/http%3A/testserver/f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff/mock_file_MKC438I.xlsx","issuance_nav_per_unit":1,"apply_date":"2024-01-01","errors":[]}'

snapshots[
    'TestDaraImportRequestAPI.test_daraRequestExists_listAPICalled_correctResponseReturned 1'
] = b'[{"created":"2024-01-01T12:12:15Z","status":"success","id":"c502ded7-7b1f-4e12-8350-542f022ce128","import_file":"http://testserver/http%3A/testserver/f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff/mock_file.xlsx","issuance_nav_per_unit":1,"apply_date":"2025-04-16"},{"created":"2024-01-01T12:12:12Z","status":"pending","id":"e4c2ff2e-5a17-448f-aace-56062b7e93a5","import_file":"http://testserver/http%3A/testserver/f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff/mock_file_MKC438I.xlsx","issuance_nav_per_unit":1,"apply_date":"2024-01-01"}]'

snapshots[
    'TestDaraImportRequestAPI.test_daraRequestWithErrorExists_getAPICalled_correctResponseReturned 1'
] = b'{"created":"2024-01-01T12:12:12Z","status":"fail","id":"c502ded7-7b1f-4e12-8350-542f022ce118","import_file":"http://testserver/http%3A/testserver/f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff/mock_file_213.xlsx","issuance_nav_per_unit":1,"apply_date":"2025-04-16","errors":[{"row":"1","message":"shit happened."},{"row":"2","message":"dafuq is this?!"},{"row":null,"message":"Stupid Non Row Error."}]}'

snapshots[
    'TestDaraImportRequestAPI.test_portfolioExists_createAPICalledWithWrongFileExtension_daraRequestRaiseError 1'
] = b'{"import_file":["File extension \xe2\x80\x9cmp4\xe2\x80\x9d is not allowed. Allowed extensions are: xlsx."]}'

snapshots[
    'TestDaraImportRequestAPI.test_portfolioExists_createAPICalled_daraProcessedSuccessfuly 1'
] = {
    'apply_date': '2024-01-01',
    'import_file': 'http://testserver/dara/f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff/dara-file2.xlsx',
    'issuance_nav_per_unit': 1,
    'status': 'pending',
}

snapshots[
    'TestDaraImportRequestAPI.test_portfolioExists_createAPICalled_daraRequestCreatedSuccessfuly 1'
] = {
    'apply_date': '2024-01-01',
    'import_file': 'http://testserver/dara/f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff/dara-file.xlsx',
    'issuance_nav_per_unit': 1,
    'status': 'pending',
}

snapshots[
    'TestDaraImportRequestAPI.test_portfolioExists_createAPIWithDifferentIssuanceNAVPerUnitCalled_daraProcessedSuccessfuly 1'
] = {
    'apply_date': '2024-01-01',
    'import_file': 'http://testserver/dara/f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff/dara-file3.xlsx',
    'issuance_nav_per_unit': 5,
    'status': 'pending',
}
