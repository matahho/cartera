import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from unittest import mock
from action_importers.ddn.models import DDNImportRequest, ImportStatusChoices
from actions.capital_raise.models import CapitalRaise, CapitalRaiseRegistration
from actions.dps.models import DPS
from actions.models import BaseAction
from actions.option_settlements.models import OptionSettlement
from notifications.models import UserNotification
from django.conf import settings


@pytest.fixture()
def mocked_ddn_import_on_commit():
    with mock.patch(
        'action_importers.ddn.models.transaction.on_commit',
        new=lambda fn: fn(),
    ) as _fixture:
        yield _fixture


class TestDDNOverallWorkflow:

    DNN_FILE_PATH = (
        settings.BASE_DIR + '/action_importers/ddn/tests/utils/daily-trades-report.xlsx'
    )
    DDN_WITH_OPTION_SETTLEMENT_FILE_PATH = (
        settings.BASE_DIR
        + '/action_importers/ddn/tests/utils/daily-trades-report-contains-option-settlement.xlsx'
    )

    @pytest.mark.django_db()
    def test_noActionExists_ddnImportRequestArrived_allImportedCorrectly(
        self,
        single_portfolio,
        mocked_ddn_import_on_commit,
        ddn_securities,
    ):

        with open(self.DNN_FILE_PATH, 'rb') as f:
            raw = f.read()

        upload = SimpleUploadedFile(
            name='test_ddn.xlsx',
            content=raw,
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )

        assert DDNImportRequest.objects.count() == 0
        assert BaseAction.objects.count() == 0
        assert UserNotification.objects.count() == 0

        ddn_request = DDNImportRequest(
            portfolio=single_portfolio,
            import_file=upload,
            apply_capital_raise=False,
            apply_dps=False,
        )

        ddn_request.save()
        ddn_request.refresh_from_db()

        assert (
            ddn_request.status == ImportStatusChoices.SUCCESS
        ), f'Import failed with: {ddn_request.error_message}'
        assert ddn_request.error_message is None
        assert BaseAction.objects.count() == 3

        assert (
            BaseAction.objects.filter(tracing_number=ddn_request.uuid).count()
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
    def test_noActionExists_ddnImportRequestArrived_allImportedWithCapitalRaiseAndDPS(
        self,
        mocked_dps_data,
        mocked_capital_raises_data,
        mocked_capital_raise_registration_data,
        single_portfolio,
        mocked_ddn_import_on_commit,
        dps_data_from_core,
        capital_raise_data_from_core,
        capital_raise_registration_data_from_core,
        ddn_securities,
    ):
        mocked_dps_data.return_value = dps_data_from_core
        mocked_capital_raises_data.return_value = capital_raise_data_from_core
        mocked_capital_raise_registration_data.return_value = (
            capital_raise_registration_data_from_core
        )

        assert CapitalRaise.objects.count() == 0
        assert CapitalRaiseRegistration.objects.count() == 0
        assert DPS.objects.count() == 0

        with open(self.DNN_FILE_PATH, 'rb') as f:
            upload = SimpleUploadedFile(
                name='test_ddn_cr_dps.xlsx',
                content=f.read(),
                content_type=(
                    'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
                ),
            )

        ddn_request = DDNImportRequest(
            portfolio=single_portfolio,
            import_file=upload,
            apply_capital_raise=True,
            apply_dps=True,
        )
        ddn_request.save()

        ddn_request.refresh_from_db()
        assert (
            ddn_request.status == ImportStatusChoices.SUCCESS
        ), f'Import failed with: {ddn_request.error_message}'
        assert CapitalRaise.objects.count() == 2
        assert CapitalRaiseRegistration.objects.count() == 1
        assert DPS.objects.count() == 1

    @pytest.mark.django_db()
    @mock.patch('securities.price_v2.Price.get_price_of_security_for_a_date')
    def test_ddnReportContainsOptionSettlementRow_callImporter_optionSettlementCreatedCorrectly(
        self,
        mocked_underlying_asset_price,
        single_portfolio,
        mocked_ddn_import_on_commit,
        ddn_securities,
        ddn_call_and_put_securities,
    ):
        mocked_underlying_asset_price.return_value = 3300
        with open(self.DDN_WITH_OPTION_SETTLEMENT_FILE_PATH, 'rb') as f:
            raw = f.read()

        upload = SimpleUploadedFile(
            name='test_ddn.xlsx',
            content=raw,
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )

        assert DDNImportRequest.objects.count() == 0
        assert BaseAction.objects.count() == 0
        assert UserNotification.objects.count() == 0

        ddn_request = DDNImportRequest(
            portfolio=single_portfolio,
            import_file=upload,
            apply_capital_raise=False,
            apply_dps=False,
        )

        ddn_request.save()
        ddn_request.refresh_from_db()

        assert (
            ddn_request.status == ImportStatusChoices.SUCCESS
        ), f'Import failed with: {ddn_request.error_message}'
        assert ddn_request.error_message is None
        assert BaseAction.objects.count() == 4
        assert OptionSettlement.objects.count() == 4
