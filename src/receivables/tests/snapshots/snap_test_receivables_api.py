# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestReceivableAPI.test_dpsActionCreated_receivablesListAPICalled_correctResponseReturned 1'
] = b'[{"datetime":"2023-01-01T12:00:00Z","type":"dps","security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"amount":200000.0,"is_checked_out":false}]'

snapshots[
    'TestReceivableAPI.test_portfolioWithReceivablesExists_receivablesListAPICalledWithCheckedOutFilter_correctResponseReturned 1'
] = b'[{"datetime":"2023-10-10T12:00:00Z","type":"dps","security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"amount":10000.0,"is_checked_out":false},{"datetime":"2023-10-10T12:00:00Z","type":"dps","security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"amount":10000.0,"is_checked_out":false},{"datetime":"2023-10-10T12:00:00Z","type":"dps","security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"amount":10000.0,"is_checked_out":false},{"datetime":"2023-10-10T12:00:00Z","type":"dps","security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"amount":10000.0,"is_checked_out":false},{"datetime":"2023-10-10T12:00:00Z","type":"dps","security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"amount":10000.0,"is_checked_out":false},{"datetime":"2023-10-10T12:00:00Z","type":"dps","security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"amount":10000.0,"is_checked_out":false},{"datetime":"2023-10-10T12:00:00Z","type":"dps","security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"amount":10000.0,"is_checked_out":false},{"datetime":"2023-10-10T12:00:00Z","type":"dps","security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"amount":10000.0,"is_checked_out":false},{"datetime":"2023-10-10T12:00:00Z","type":"dps","security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"amount":10000.0,"is_checked_out":false}]'

snapshots[
    'TestReceivableAPI.test_portfolioWithReceivablesExists_receivablesListAPICalledWithDatetimeFilter_correctResponseReturned 1'
] = b'[{"datetime":"2020-01-01T02:00:00Z","type":"","security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"amount":100.0,"is_checked_out":false}]'

snapshots[
    'TestReceivableAPI.test_portfolioWithReceivablesExists_receivablesListAPICalledWithNotCheckedOutFilter_correctResponseReturned 1'
] = b'[{"datetime":"2023-10-10T12:00:00Z","type":"dps","security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"amount":10000.0,"is_checked_out":true}]'

snapshots[
    'TestReceivableAPI.test_portfolioWithReceivablesExists_receivablesListAPICalled_correctResponseReturned 1'
] = b'[{"datetime":"2023-10-10T12:00:00Z","type":"dps","security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"amount":10000.0,"is_checked_out":false},{"datetime":"2023-10-10T12:00:00Z","type":"dps","security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"amount":10000.0,"is_checked_out":false},{"datetime":"2023-10-10T12:00:00Z","type":"dps","security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"amount":10000.0,"is_checked_out":false},{"datetime":"2023-10-10T12:00:00Z","type":"dps","security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"amount":10000.0,"is_checked_out":false},{"datetime":"2023-10-10T12:00:00Z","type":"dps","security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"amount":10000.0,"is_checked_out":false},{"datetime":"2023-10-10T12:00:00Z","type":"dps","security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"amount":10000.0,"is_checked_out":false},{"datetime":"2023-10-10T12:00:00Z","type":"dps","security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"amount":10000.0,"is_checked_out":false},{"datetime":"2023-10-10T12:00:00Z","type":"dps","security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"amount":10000.0,"is_checked_out":false},{"datetime":"2023-10-10T12:00:00Z","type":"dps","security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"amount":10000.0,"is_checked_out":false},{"datetime":"2023-10-10T12:00:00Z","type":"dps","security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"amount":10000.0,"is_checked_out":false}]'

snapshots[
    'TestReceivableAPI.test_portfolioWithSomeCheckedOutReceivablesExists_receivablesListAPICalled_correctResponseReturned 1'
] = b'[{"datetime":"2023-10-10T12:00:00Z","type":"dps","security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"amount":10000.0,"is_checked_out":false},{"datetime":"2023-10-10T12:00:00Z","type":"dps","security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"amount":10000.0,"is_checked_out":false},{"datetime":"2023-10-10T12:00:00Z","type":"dps","security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"amount":10000.0,"is_checked_out":false},{"datetime":"2023-10-10T12:00:00Z","type":"dps","security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"amount":10000.0,"is_checked_out":false},{"datetime":"2023-10-10T12:00:00Z","type":"dps","security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"amount":10000.0,"is_checked_out":false},{"datetime":"2023-10-10T12:00:00Z","type":"dps","security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"amount":10000.0,"is_checked_out":false},{"datetime":"2023-10-10T12:00:00Z","type":"dps","security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"amount":10000.0,"is_checked_out":false},{"datetime":"2023-10-10T12:00:00Z","type":"dps","security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"amount":10000.0,"is_checked_out":false},{"datetime":"2023-10-10T12:00:00Z","type":"dps","security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"amount":10000.0,"is_checked_out":false},{"datetime":"2023-10-10T12:00:00Z","type":"dps","security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"amount":10000.0,"is_checked_out":true}]'

snapshots[
    'TestReceivableAPI.test_userIsNotMangerOfPortfolio_receivablesListAPICalled_errorReturned 1'
] = b'{"detail":"You do not have permission to perform this action."}'
