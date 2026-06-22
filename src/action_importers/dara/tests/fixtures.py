import datetime
from unittest import mock

import pytest
from model_bakery import baker

from action_importers.dara.excel_importer import CSDAssetType
from action_importers.dara.models import (
    ImportStatusChoices,
    DaraImportRequest,
)


@pytest.fixture
def dara_import_request(single_portfolio) -> DaraImportRequest:
    return baker.make(
        'dara.DaraImportRequest',
        portfolio=single_portfolio,
        uuid='e4c2ff2e-5a17-448f-aace-56062b7e93a5',
        status=ImportStatusChoices.PENDING,
        created=datetime.datetime(2024, 1, 1, 12, 12, 12),
        import_file='http://testserver/f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff/mock_file_MKC438I.xlsx',
        error_message=None,
        issuance_nav_per_unit=1,
        apply_date=datetime.date(2024, 1, 1),
    )


@pytest.fixture
def dara_json_records(ddn_securities, brokers):
    return [
        {
            'security_symbol': ddn_securities[i % 3].symbol,
            'security_deposit_volume': i * 100,
            'total_paid': i * 1000,
            'asset_type': CSDAssetType.NORMAL,
            'broker_name': str(brokers[i % 3].name),
        }
        for i in range(1, 21)
    ]


@pytest.fixture
def dara_json_rows_with_none_total_paid(ddn_securities):
    return [
        [
            str(i + 1),  # row_number
            'nonsense',  # share_holder_code
            ddn_securities[i % 3].symbol,  # security_symbol
            'a company',  # company_name
            str(i * 100),  # security_deposit_volume
            str(i * 100),  # tradeable_volume
            '',  # total_paid
            '1',  # percentage
            CSDAssetType.NORMAL,  # asset_type,
            'Robin Hood',  # broker_name
            'Normal',  # status
        ]
        for i in range(1, 6)
    ]


@pytest.fixture
def mocked_empty_core_meetings_api(request):
    if 'no_mock_core' not in request.keywords:
        mock_data = []
        with mock.patch(
            'action_importers.meeting_appliers.base_meeting_applier.BaseMeetingApplier._get_meetings_from_core_api',
            return_value=mock_data,
        ):
            yield
