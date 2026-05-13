import pytest
from model_bakery import baker
import datetime
from unittest import mock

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
def dara_json_records(ddn_securities):
    return [
        {
            'security_symbol': ddn_securities[i % 3].symbol,
            'security_deposit_volume': i * 100,
            'total_paid': i * 1000,
            'asset_type': CSDAssetType.NORMAL,
        }
        for i in range(1, 21)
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
