# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestCapitalRaiseAPI.test_capitalRaiseExists_updateAPICalled_capitalRaiseUpdatedCorrectly 1'
] = b'{"security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"stock_right_security":{"id":"9090","name":"sec2-stock-right","symbol":"bar\xd8\xad"},"uuid":"bd4d6db5-c7e6-469d-a033-578d4445c2fb","action_type":"capital_raise","datetime":"2023-01-01T12:00:00Z","capital_before_raise":200000.0,"market_cap_before_raise":700000.0,"owned_share_count_before_raise":200.0,"outsiders_equity_amount":60000.0,"share_premium_amount":1000.0,"accumulated_profit_amount":2000.0,"retained_earnings_amount":3000.0,"revaluation_amount":4000.0}'

snapshots[
    'TestCapitalRaiseAPI.test_userOwnASecurity_capitalRaiseWithInvalidSharePremiumData_BadRequestErrorReturnedByDRFExHandler 1'
] = b'{"detail":{"non_field_error":"Error"}}'

snapshots[
    'TestCapitalRaiseRegistrationAPI.test_capitalRaiseRegistrationExists_updateAPICalled_registrationUpdatedCorrectly 1'
] = b'{"security":{"id":"an_id_is_here","name":"foo","symbol":"bar"},"uuid":"bd4d6db5-c7e6-469d-a033-578d4445c2ab","action_type":"capital_raise_registration","datetime":"2023-10-10T10:10:10Z","registered_bonus_share_counts":269}'
