# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc

from __future__ import unicode_literals
from securities.models.option_details import OptionPositionChoices
from snapshottest import GenericRepr, Snapshot


snapshots = Snapshot()

snapshots[
    'TestOptionExcelExporter.test_portfolioWithOptionsExists_tryToExportThemIntoExcel_exportedCorrectly 1'
] = [
    {
        'cost': 0,
        'cost_per_share': -0.0,
        'expiration_date': GenericRepr('datetime.date(2024, 1, 1)'),
        'id': '9089',
        'name': 'putin-stock',
        'option_type': 'put',
        'position': OptionPositionChoices.Short,
        'strike_price': 900,
        'symbol': 'طunluck',
        'underlying_asset': {
            'id': 'an_id_is_here',
            'name': 'foo',
            'security_type': 'stock',
            'symbol': 'bar',
        },
        'value': -330000,
        'volume': -330,
    }
]

snapshots[
    'TestOptionExcelExporter.test_portfolioWithoutAnyOptionsExists_tryToExportThemIntoExcel_emptyExcelEportedCorrectly 1'
] = []

snapshots[
    'TestOptionExcelExporterAPI.test_portfolioExists_optionExportAPICalledWithWrongUUID_errorReturned 1'
] = b'{"detail":"Not found."}'

snapshots[
    'TestOptionExcelExporterAPI.test_userNotOwnerOfPortfolio_optionExportAPICalled_errorReturned 1'
] = b'{"detail":"You do not have permission to perform this action."}'
