import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from unittest import mock

from action_importers.brokers_importers.models import BrokerTradeImportRequest
from action_importers.ddn.models import ImportStatusChoices
from actions.capital_raise.models import CapitalRaise, CapitalRaiseRegistration
from actions.dps.models import DPS
from actions.models import BaseAction
from brokers.models.broker import BrokerOMSChoice
from notifications.models import UserNotification
from django.conf import settings


@pytest.fixture()
def mocked_broker_importer_import_on_commit():
    with mock.patch(
        'action_importers.brokers_importers.models.broker_trade_import_request.transaction.on_commit',
        new=lambda fn: fn(),
    ) as _fixture:
        yield _fixture


class TestBrokerImporterOverallWorkflow:

    SAHRA_FILE_PATH = (
        settings.BASE_DIR
        + '/action_importers/brokers_importers/tests/utils/Sahra-Sample.xlsx'
    )

    @pytest.mark.django_db()
    def test_noActionExists_sahraImportRequestArrived_allImportedCorrectly(
        self,
        single_portfolio,
        mocked_broker_importer_import_on_commit,
        ddn_securities,
        broker,
    ):

        broker.oms = BrokerOMSChoice.SAHRA
        broker.save()

        with open(self.SAHRA_FILE_PATH, 'rb') as f:
            raw = f.read()

        upload = SimpleUploadedFile(
            name='test_sahra.xlsx',
            content=raw,
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )

        assert BrokerTradeImportRequest.objects.count() == 0
        assert BaseAction.objects.count() == 0
        assert UserNotification.objects.count() == 0

        sahra_import_request = BrokerTradeImportRequest(
            portfolio=single_portfolio,
            import_file=upload,
            apply_capital_raise=False,
            apply_dps=False,
            broker=broker,
        )

        sahra_import_request.save()
        sahra_import_request.refresh_from_db()

        assert (
            sahra_import_request.status == ImportStatusChoices.SUCCESS
        ), f'Import failed with: {sahra_import_request.error_message}'
        assert sahra_import_request.error_message is None
        assert BaseAction.objects.count() == 3

        assert (
            BaseAction.objects.filter(tracing_number=sahra_import_request.uuid).count()
            == BaseAction.objects.count()
        )

        assert UserNotification.objects.filter(portfolio=single_portfolio).exists()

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
    def test_noActionExists_sahraImportRequestArrived_allImportedWithCapitalRaiseAndDPS(
        self,
        mocked_dps_data,
        mocked_capital_raises_data,
        mocked_capital_raise_registration_data,
        single_portfolio,
        mocked_broker_importer_import_on_commit,
        dps_data_from_core,
        capital_raise_data_from_core,
        capital_raise_registration_data_from_core,
        ddn_securities,
        broker,
    ):

        broker.oms = BrokerOMSChoice.SAHRA
        broker.save()

        mocked_dps_data.return_value = dps_data_from_core
        mocked_capital_raises_data.return_value = capital_raise_data_from_core
        mocked_capital_raise_registration_data.return_value = (
            capital_raise_registration_data_from_core
        )

        assert CapitalRaise.objects.count() == 0
        assert CapitalRaiseRegistration.objects.count() == 0
        assert DPS.objects.count() == 0

        with open(self.SAHRA_FILE_PATH, 'rb') as f:
            upload = SimpleUploadedFile(
                name='test_sahra_cr_dps.xlsx',
                content=f.read(),
                content_type=(
                    'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
                ),
            )

        sahra_import_request = BrokerTradeImportRequest(
            portfolio=single_portfolio,
            import_file=upload,
            apply_capital_raise=True,
            apply_dps=True,
            broker=broker,
        )
        sahra_import_request.save()

        sahra_import_request.refresh_from_db()
        assert (
            sahra_import_request.status == ImportStatusChoices.SUCCESS
        ), f'Import failed with: {sahra_import_request.error_message}'

        assert CapitalRaise.objects.count() == 2
        assert CapitalRaiseRegistration.objects.count() == 1
        assert DPS.objects.count() == 1
