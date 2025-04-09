# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestReceivableExcelExporter.test_portfolioWithSomeReceivables_tryToExportThemIntoExcel_exportedCorrectly 1'
] = [
    {
        'amount': 10000,
        'amount_per_share': 100.0,
        'checkout_datetime': None,
        'datetime': '2023-10-10T12:00:00Z',
        'is_checked_out': False,
        'portfolio': {'name': 'porfto', 'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff'},
        'security': {
            'id': 'an_id_is_here',
            'name': 'foo',
            'security_type': 'stock',
            'symbol': 'bar',
        },
        'share_count': 100,
        'type': 'dismissed_stock_right',
    },
    {
        'amount': 10201,
        'amount_per_share': 101.0,
        'checkout_datetime': None,
        'datetime': '2023-10-10T12:00:10Z',
        'is_checked_out': False,
        'portfolio': {'name': 'porfto', 'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff'},
        'security': {
            'id': 'an_id_is_here',
            'name': 'foo',
            'security_type': 'stock',
            'symbol': 'bar',
        },
        'share_count': 101,
        'type': 'dismissed_stock_right',
    },
    {
        'amount': 10404,
        'amount_per_share': 102.0,
        'checkout_datetime': None,
        'datetime': '2023-10-10T12:00:20Z',
        'is_checked_out': False,
        'portfolio': {'name': 'porfto', 'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff'},
        'security': {
            'id': 'an_id_is_here',
            'name': 'foo',
            'security_type': 'stock',
            'symbol': 'bar',
        },
        'share_count': 102,
        'type': 'dismissed_stock_right',
    },
    {
        'amount': 10609,
        'amount_per_share': 103.0,
        'checkout_datetime': None,
        'datetime': '2023-10-10T12:00:30Z',
        'is_checked_out': False,
        'portfolio': {'name': 'porfto', 'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff'},
        'security': {
            'id': 'an_id_is_here',
            'name': 'foo',
            'security_type': 'stock',
            'symbol': 'bar',
        },
        'share_count': 103,
        'type': 'dismissed_stock_right',
    },
    {
        'amount': 10816,
        'amount_per_share': 104.0,
        'checkout_datetime': None,
        'datetime': '2023-10-10T12:00:40Z',
        'is_checked_out': False,
        'portfolio': {'name': 'porfto', 'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff'},
        'security': {
            'id': 'an_id_is_here',
            'name': 'foo',
            'security_type': 'stock',
            'symbol': 'bar',
        },
        'share_count': 104,
        'type': 'dismissed_stock_right',
    },
    {
        'amount': 11025,
        'amount_per_share': 105.0,
        'checkout_datetime': None,
        'datetime': '2023-10-10T12:00:50Z',
        'is_checked_out': False,
        'portfolio': {'name': 'porfto', 'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff'},
        'security': {
            'id': 'an_id_is_here',
            'name': 'foo',
            'security_type': 'stock',
            'symbol': 'bar',
        },
        'share_count': 105,
        'type': 'dismissed_stock_right',
    },
    {
        'amount': 11236,
        'amount_per_share': 106.0,
        'checkout_datetime': None,
        'datetime': '2023-10-10T12:01:00Z',
        'is_checked_out': False,
        'portfolio': {'name': 'porfto', 'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff'},
        'security': {
            'id': 'an_id_is_here',
            'name': 'foo',
            'security_type': 'stock',
            'symbol': 'bar',
        },
        'share_count': 106,
        'type': 'dismissed_stock_right',
    },
    {
        'amount': 11449,
        'amount_per_share': 107.0,
        'checkout_datetime': None,
        'datetime': '2023-10-10T12:01:10Z',
        'is_checked_out': False,
        'portfolio': {'name': 'porfto', 'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff'},
        'security': {
            'id': 'an_id_is_here',
            'name': 'foo',
            'security_type': 'stock',
            'symbol': 'bar',
        },
        'share_count': 107,
        'type': 'dismissed_stock_right',
    },
    {
        'amount': 11664,
        'amount_per_share': 108.0,
        'checkout_datetime': None,
        'datetime': '2023-10-10T12:01:20Z',
        'is_checked_out': False,
        'portfolio': {'name': 'porfto', 'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff'},
        'security': {
            'id': 'an_id_is_here',
            'name': 'foo',
            'security_type': 'stock',
            'symbol': 'bar',
        },
        'share_count': 108,
        'type': 'dismissed_stock_right',
    },
    {
        'amount': 11881,
        'amount_per_share': 109.0,
        'checkout_datetime': None,
        'datetime': '2023-10-10T12:01:30Z',
        'is_checked_out': False,
        'portfolio': {'name': 'porfto', 'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff'},
        'security': {
            'id': 'an_id_is_here',
            'name': 'foo',
            'security_type': 'stock',
            'symbol': 'bar',
        },
        'share_count': 109,
        'type': 'dismissed_stock_right',
    },
]

snapshots[
    'TestReceivableExcelExporterAPI.test_portfolioExists_exportAPICalledWithWrongUUID_errorReturned 1'
] = b'{"detail":"Not found."}'

snapshots[
    'TestReceivableExcelExporterAPI.test_userNotOwnerOfPortfolio_RecievableExportAPICalled_errorReturned 1'
] = b'{"detail":"You do not have permission to perform this action."}'
