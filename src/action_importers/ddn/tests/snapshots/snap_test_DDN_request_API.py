# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestDDNImportRequestAPI.test_ddnRequestExists_deleteAPICalled_requestAndAllActionsDeleted 1'
] = b''

snapshots[
    'TestDDNImportRequestAPI.test_ddnRequestExists_getAPICalled_correctResponseReturned 1'
] = b'{"created":"2024-01-01T12:12:12Z","status":"pending","id":"c502ded7-7b1f-4e12-8350-542f022ce118","import_file":"http://testserver/http%3A/testserver/f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff/mock_file_MKC438I.xlsx","apply_dps":false,"apply_capital_raise":false,"has_warning":false,"errors":[],"warnings":[]}'

snapshots[
    'TestDDNImportRequestAPI.test_ddnRequestExists_listAPICalled_correctResponseReturned 1'
] = b'[{"created":"2024-01-01T12:12:15Z","status":"success","id":"c502ded7-7b1f-4e12-8350-542f022ce128","import_file":"http://testserver/http%3A/testserver/f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff/mock_file.xlsx","apply_dps":false,"apply_capital_raise":false,"has_warning":false},{"created":"2024-01-01T12:12:12Z","status":"pending","id":"c502ded7-7b1f-4e12-8350-542f022ce118","import_file":"http://testserver/http%3A/testserver/f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff/mock_file_MKC438I.xlsx","apply_dps":false,"apply_capital_raise":false,"has_warning":false}]'

snapshots[
    'TestDDNImportRequestAPI.test_ddnRequestWithErrorExists_getAPICalled_correctResponseReturned 1'
] = b'{"created":"2024-01-01T12:12:12Z","status":"fail","id":"c502ded7-7b1f-4e12-8350-542f022ce118","import_file":"http://testserver/http%3A/testserver/f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff/mock_file_213.xlsx","apply_dps":false,"apply_capital_raise":false,"has_warning":false,"errors":[{"row":"1","message":"shit happened."},{"row":"2","message":"dafuq is this?!"},{"row":null,"message":"Stupid Non Row Error."}],"warnings":[]}'

snapshots[
    'TestDDNImportRequestAPI.test_ddnRequestWithWarningsExists_getAPICalled_correctResponseReturned 1'
] = b'{"created":"2024-01-01T12:12:12Z","status":"success","id":"c502ded7-7b1f-4e12-8350-542f022ce118","import_file":"http://testserver/http%3A/testserver/f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff/mock_file_213.xlsx","apply_dps":false,"apply_capital_raise":false,"has_warning":true,"errors":[],"warnings":[{"row":"1","message":"shit happened."},{"row":"2","message":"dafuq is this?!"},{"row":null,"message":"Stupid Non Row Error."}]}'

snapshots[
    'TestDDNImportRequestAPI.test_ddnRequestWithWarningsExists_listAPICalled_hasWarningFieldIsTrue 1'
] = b'[{"created":"2024-01-01T12:12:12Z","status":"success","id":"c502ded7-7b1f-4e12-8350-542f022ce118","import_file":"http://testserver/http%3A/testserver/f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff/mock_file_213.xlsx","apply_dps":false,"apply_capital_raise":false,"has_warning":true}]'

snapshots[
    'TestDDNImportRequestAPI.test_portfolioExists_createAPICalledWithWrongFileExtension_errorRaised 1'
] = b'{"import_file":["File extension \xe2\x80\x9cmp4\xe2\x80\x9d is not allowed. Allowed extensions are: xlsx."]}'

snapshots[
    'TestDDNImportRequestAPI.test_portfolioExists_createAPICalled_ddnProcessedSuccessfuly 1'
] = {
    'apply_capital_raise': False,
    'apply_dps': False,
    'has_warning': False,
    'import_file': 'http://testserver/ddn/f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff/ddn-file2.xlsx',
    'status': 'pending',
}

snapshots[
    'TestDDNImportRequestAPI.test_portfolioExists_createAPICalled_requestCreatedSuccessfuly 1'
] = {
    'apply_capital_raise': False,
    'apply_dps': False,
    'has_warning': False,
    'import_file': 'http://testserver/ddn/f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff/ddn-file.xlsx',
    'status': 'pending',
}
