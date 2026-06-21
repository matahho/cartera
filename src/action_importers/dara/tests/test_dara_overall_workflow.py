import datetime

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from unittest import mock

from action_importers.dara.models import DaraImportRequest
from action_importers.utils import ImportStatusChoices
from actions.capital_raise.models import CapitalRaise, CapitalRaiseRegistration
from actions.dps.models import DPS
from actions.models import BaseAction
from actions.security_deposits.models import SecurityDeposit
from notifications.models import UserNotification
from django.conf import settings


@pytest.fixture()
def mocked_dara_import_on_commit():
    with mock.patch(
        'action_importers.dara.models.transaction.on_commit',
        new=lambda fn: fn(),
    ) as _fixture:
        yield _fixture


class TestDARAOverallWorkflow:

    DNN_FILE_PATH = (
        settings.BASE_DIR + '/action_importers/dara/tests/utils/portfo-report.xlsx'
    )

    @pytest.mark.django_db()
    @mock.patch(
        'action_importers.meeting_appliers.capital_raise_registration_applier'
        '.CapitalRaiseRegistrationApplier._get_meetings_from_core_api'
    )
    @mock.patch(
        'action_importers.meeting_appliers.capital_raise_applier.CapitalRaiseApplier._get_meetings_from_core_api'
    )
    @mock.patch(
        'action_importers.meeting_appliers.dps_applier.DPSApplier._get_meetings_from_core_api'
    )
    @pytest.mark.django_db()
    def test_noActionExists_daraImportRequestArrived_allImportedCorrectly(
        self,
        mocked_dps_data,
        mocked_capital_raises_data,
        mocked_capital_raise_registration_data,
        single_portfolio,
        mocked_dara_import_on_commit,
        ddn_securities,
        dps_data_from_core,
        capital_raise_data_from_core,
        capital_raise_registration_data_from_core,
        brokers,
    ):
        mocked_dps_data.return_value = dps_data_from_core
        mocked_capital_raises_data.return_value = capital_raise_data_from_core
        mocked_capital_raise_registration_data.return_value = (
            capital_raise_registration_data_from_core
        )

        with open(self.DNN_FILE_PATH, 'rb') as f:
            raw = f.read()

        upload = SimpleUploadedFile(
            name='test_dara.xlsx',
            content=raw,
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )

        assert DaraImportRequest.objects.count() == 0
        assert BaseAction.objects.count() == 0
        assert UserNotification.objects.count() == 0

        dara_request = DaraImportRequest(
            portfolio=single_portfolio,
            import_file=upload,
            issuance_nav_per_unit=1,
            apply_date=datetime.date(2015, 1, 1),
        )

        dara_request.save()
        dara_request.refresh_from_db()
        assert dara_request.error_message is None

        assert (
            dara_request.status == ImportStatusChoices.SUCCESS
        ), f'Import failed with: {dara_request.error_message}'

        assert SecurityDeposit.objects.count() == 3

        assert DPS.objects.count() == 1
        assert CapitalRaise.objects.count() == 2
        assert CapitalRaiseRegistration.objects.count() == 1

        assert (
            BaseAction.objects.filter(tracing_number=dara_request.uuid).count()
            == BaseAction.objects.count()
        )

        assert UserNotification.objects.filter(portfolio=single_portfolio).exists()
