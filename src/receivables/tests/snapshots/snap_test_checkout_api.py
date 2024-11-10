# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestReceivableCheckoutAndDepositAPI.test_checkedOutReceivableExists_checkoutAndDepositAPICalled_correctErrorReturned 1'
] = b'{"checkout_datetime":["This field is required."]}'

snapshots[
    'TestReceivableCheckoutAndDepositAPI.test_receivableExists_checkoutAndDepositAPICalledWithNoCheckoutDatetime_badRequestReturned 1'
] = b'{"checkout_datetime":["This field is required."]}'

snapshots[
    'TestReceivableCheckoutAndDepositAPI.test_receivableExists_checkoutAndDepositAPICalled_receivableCheckedOutCorrectly 1'
] = {
    'amount': 200000,
    'amount_per_share': 2000.0,
    'checkout_datetime': '2023-01-02T12:00:00Z',
    'datetime': '2023-01-01T12:00:00Z',
    'is_checked_out': True,
    'portfolio': {'name': 'porfto', 'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff'},
    'security': {
        'id': 'an_id_is_here',
        'name': 'foo',
        'security_type': 'stock',
        'symbol': 'bar',
    },
    'share_count': 100,
    'type': 'dps',
}

snapshots[
    'TestReceivableCheckoutAndDepositAPI.test_receivableWithPaydayExists_checkoutAndDepositAPICalled_receivableIsNotNegative 1'
] = {
    'amount': 200000,
    'amount_per_share': 2000.0,
    'checkout_datetime': '2023-01-02T12:00:00Z',
    'datetime': '2023-01-01T12:00:00Z',
    'is_checked_out': True,
    'portfolio': {'name': 'porfto', 'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff'},
    'security': {
        'id': 'an_id_is_here',
        'name': 'foo',
        'security_type': 'stock',
        'symbol': 'bar',
    },
    'share_count': 100,
    'type': 'dps',
}

snapshots[
    'TestReceivableCheckoutAndDepositAPI.test_userIsNotOwnerOfPortfolio_checkoutAndDepositAPICalled_correctErrorReturned 1'
] = b'{"detail":"You do not have permission to perform this action."}'

snapshots[
    'TestReceivableCheckoutAndDepositAPI.test_userIsOwnerButReceivableDoesNotBelongToHisPortfolio_checkoutAndDepositAPICalled_correctErrorReturned 1'
] = b'{"detail":"Not found."}'

snapshots[
    'TestReceivableCheckoutAndWithdrawAPI.test_checkedOutReceivableExists_checkoutAndWithdrawAPICalled_correctErrorReturned 1'
] = b'{"non_field_errors":["Requested receivable has been checked out before"]}'

snapshots[
    'TestReceivableCheckoutAndWithdrawAPI.test_receivableExists_checkoutAndWithdrawAPICalledWithNoCheckoutDatetime_badRequestReturned 1'
] = b'{"checkout_datetime":["This field is required."]}'

snapshots[
    'TestReceivableCheckoutAndWithdrawAPI.test_receivableExists_checkoutAndWithdrawAPICalled_receivableCheckedOutCorrectly 1'
] = {
    'amount': 200000,
    'amount_per_share': 2000.0,
    'checkout_datetime': '2023-01-02T12:00:00Z',
    'datetime': '2023-01-01T12:00:00Z',
    'is_checked_out': True,
    'portfolio': {'name': 'porfto', 'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff'},
    'security': {
        'id': 'an_id_is_here',
        'name': 'foo',
        'security_type': 'stock',
        'symbol': 'bar',
    },
    'share_count': 100,
    'type': 'dps',
}

snapshots[
    'TestReceivableCheckoutAndWithdrawAPI.test_receivableWithPaydayExists_checkoutAndDepositAPICalled_receivableIsNotNegative 1'
] = {
    'amount': 200000,
    'amount_per_share': 2000.0,
    'checkout_datetime': '2023-01-02T12:00:00Z',
    'datetime': '2023-01-01T12:00:00Z',
    'is_checked_out': True,
    'portfolio': {'name': 'porfto', 'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff'},
    'security': {
        'id': 'an_id_is_here',
        'name': 'foo',
        'security_type': 'stock',
        'symbol': 'bar',
    },
    'share_count': 100,
    'type': 'dps',
}

snapshots[
    'TestReceivableCheckoutAndWithdrawAPI.test_userIsNotOwnerOfPortfolio_checkoutAndWithdrawAPICalled_correctErrorReturned 1'
] = b'{"detail":"You do not have permission to perform this action."}'

snapshots[
    'TestReceivableCheckoutAndWithdrawAPI.test_userIsOwnerButReceivableDoesNotBelongToHisPortfolio_checkoutAndWithdrawAPICalled_correctErrorReturned 1'
] = b'{"detail":"Not found."}'
