# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestUnderwriteAPI.test_noUnderwriteExists_tryToCreateNewOneButManagerNotOwnerOfPortfolio_permissionErrorRaised 1'
] = b'{"detail":"You do not have permission to perform this action."}'

snapshots[
    'TestUnderwriteAPI.test_noUnderwriteExists_tryToCreateOneWithInvalidUnderlyingAssetOrSecurity_Error400 1'
] = b'{"underlying_asset_id":["Security does not exist"]}'

snapshots[
    'TestUnderwriteAPI.test_noUnderwriteExists_tryToCreateOneWithInvalidUnderlyingAssetOrSecurity_Error400 2'
] = b'{"security_id":["Security does not exist"]}'

snapshots[
    'TestUnderwriteAPI.test_underwriteExists_tryToDeleteUnderwrite_deletedCorrectly 1'
] = b''

snapshots[
    'TestUnderwriteAPI.test_underwriteExists_tryToUpdateIt_updatedCorrectly 1'
] = b'{"uuid":"64c4d0f9-0bf8-4632-aecb-5f429407180e","inoperative_price":1000,"total_value":999999,"volume":2000,"datetime":"2023-01-05T12:00:00Z","security":{"id":"underwrite_enigma_id","name":"underwrites-foo","symbol":"underwrites-bar","security_type":"stock"},"underlying_asset":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"}}'

snapshots[
    'TestUnderwriteAPI.test_underwriteExists_tryToUpdateItsSecurity_securityCannotBeUpdated 1'
] = b'{"uuid":"64c4d0f9-0bf8-4632-aecb-5f429407180e","inoperative_price":1000,"total_value":999999,"volume":2000,"datetime":"2023-01-05T12:00:00Z","security":{"id":"underwrite_enigma_id","name":"underwrites-foo","symbol":"underwrites-bar","security_type":"stock"},"underlying_asset":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"}}'
