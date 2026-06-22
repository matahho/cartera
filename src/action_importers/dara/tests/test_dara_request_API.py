import datetime
from unittest import mock

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from model_bakery import baker
from rest_framework.reverse import reverse

from action_importers.dara.excel_importer import CSDAssetType
from action_importers.exceptions import ImporterRowErrorWrapper
from action_importers.dara.models import ImportStatusChoices, DaraImportRequest

from actions.capital_raise.models import CapitalRaise, CapitalRaiseRegistration
from actions.dps.models import DPS
from actions.models import BaseAction
from notifications.models import UserNotification


@pytest.fixture
def mocked_dara_import_on_commit():
    with mock.patch(
        'action_importers.dara.models.transaction.on_commit', new=lambda fn: fn()
    ) as _fixture:
        yield _fixture


class TestDaraImportRequestAPI:
    @pytest.mark.django_db
    def test_daraRequestExists_listAPICalled_correctResponseReturned(
        self,
        dara_import_request,
        mocked_empty_core_meetings_api,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        baker.make(
            'dara.DaraImportRequest',
            portfolio=single_portfolio,
            uuid='c502ded7-7b1f-4e12-8350-542f022ce128',
            status=ImportStatusChoices.SUCCESS,
            created=datetime.datetime(2024, 1, 1, 12, 12, 15),
            import_file='http://testserver/f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff/mock_file.xlsx',
            issuance_nav_per_unit=1,
            apply_date=datetime.date(2025, 4, 16),
        )
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:dara-import-requests:dara-import-requests-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            )
        )
        snapshot.assert_match(response.content)

    @pytest.mark.django_db
    def test_daraRequestExists_deleteAPICalled_requestAndAllActionsDeleted(
        self,
        api_client_with_auth_header,
        dummy_action,
        single_portfolio,
        snapshot,
    ):
        dara = baker.make(
            'dara.DaraImportRequest',
            portfolio=single_portfolio,
            uuid='c502ded7-7b1f-4e12-8350-542f022ce128',
            status=ImportStatusChoices.SUCCESS,
            created=datetime.datetime(2024, 1, 1, 12, 12, 15),
            import_file='http://testserver/f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff/mock_file.xlsx',
        )
        dummy_action.tracing_number = dara.uuid
        dummy_action.set_actor('dara_importer')
        dummy_action.save()

        assert BaseAction.objects.count() == 1
        assert DaraImportRequest.objects.count() == 1

        response = api_client_with_auth_header.delete(
            reverse(
                'portfolios:dara-import-requests:dara-import-requests-detail',
                kwargs={'portfolio_uuid': single_portfolio.uuid, 'uuid': dara.uuid},
            )
        )

        snapshot.assert_match(response.content)
        assert response.status_code == 204
        assert BaseAction.objects.count() == 0
        assert DaraImportRequest.objects.count() == 0

    @pytest.mark.django_db
    def test_daraRequestExists_getAPICalled_correctResponseReturned(
        self,
        dara_import_request,
        mocked_empty_core_meetings_api,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:dara-import-requests:dara-import-requests-detail',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': dara_import_request.uuid,
                },
            )
        )
        snapshot.assert_match(response.content)

    @pytest.mark.django_db
    def test_daraRequestWithErrorExists_getAPICalled_correctResponseReturned(
        self,
        api_client_with_auth_header,
        mocked_empty_core_meetings_api,
        single_portfolio,
        snapshot,
    ):
        dara = baker.make(
            'dara.DaraImportRequest',
            portfolio=single_portfolio,
            uuid='c502ded7-7b1f-4e12-8350-542f022ce118',
            status=ImportStatusChoices.FAIL,
            created=datetime.datetime(2024, 1, 1, 12, 12, 12),
            import_file='http://testserver/f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff/mock_file_213.xlsx',
            error_message=f'{ImporterRowErrorWrapper.MESSAGE_PREFIX} 1: shit happened.'
            f'\n{ImporterRowErrorWrapper.MESSAGE_PREFIX} 2: dafuq is this?!\nStupid Non Row Error.',
            issuance_nav_per_unit=1,
            apply_date=datetime.date(2025, 4, 16),
        )
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:dara-import-requests:dara-import-requests-detail',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': dara.uuid,
                },
            )
        )
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioExists_createAPICalled_daraRequestCreatedSuccessfuly(
        self,
        api_client_with_auth_header,
        mocked_empty_core_meetings_api,
        single_portfolio,
        snapshot,
    ):
        file = SimpleUploadedFile('dara-file.xlsx', b'file_content')
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:dara-import-requests:dara-import-requests-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            {
                'import_file': file,
                'issuance_nav_per_unit': 1,
                'apply_date': datetime.date(2024, 1, 1),
            },
            format='multipart',
        )
        response_json = response.json()
        response_json.pop('id')
        response_json.pop('created')
        snapshot.assert_match(response_json)

    @pytest.mark.django_db
    def test_portfolioExists_createAPICalledWithWrongFileExtension_daraRequestRaiseError(
        self,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        file = SimpleUploadedFile('dara-file.mp4', b'file_content')
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:dara-import-requests:dara-import-requests-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            {
                'import_file': file,
                'issuance_nav_per_unit': 1,
                'apply_date': '2024-01-01',
            },
            format='multipart',
        )
        snapshot.assert_match(response.content)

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
    @mock.patch(
        'action_importers.dara.excel_importer.DaraExcelImporter._convert_file_to_json'
    )
    def test_portfolioExists_createAPICalledWithRecordsContaingMeetings_daraRequestCreatedSuccessfuly(
        self,
        mocked_records,
        mocked_dps_data,
        mocked_capital_raises_data,
        mocked_capital_raise_registrations_data,
        mocked_empty_core_meetings_api,
        ddn_securities,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
        mocked_dara_import_on_commit,
        brokers,
    ):
        mocked_records.return_value = [
            {
                'security_symbol': ddn_securities[0].symbol,
                'security_deposit_volume': 100,
                'total_paid': 1000,
                'asset_type': CSDAssetType.NORMAL,
                'broker_name': brokers[1].name,
            }
        ]
        mocked_dps_data.return_value = [
            {
                'security_id': ddn_securities[0].enigma_id,
                'decision_date': '2023-12-02',
                'tracing_number': '71827398127398',
                'dps': '1000',
                'is_revised': False,
            }
        ]

        mocked_capital_raises_data.return_value = [
            {
                'security_id': ddn_securities[0].enigma_id,
                'decision_date': str(datetime.date(2023, 1, 3)),
                'tracing_number': '71827398127398',
                'license_id': '71827398127398',
                'capital_before_raise': '20',
                'outsiders_equity_amount': '0',
                'outsiders_equity_with_stock_right_denial_amount': '0',
                'accumulated_profit_amount': '0',
                'retained_earnings_amount': '0',
                'revaluation_amount': '0',
                'share_premium_amount': '40',
                'market_cap_before_raise': '120',
                'is_revised': False,
            },
            {
                'security_id': ddn_securities[0].enigma_id,
                'decision_date': str(datetime.date(2023, 1, 11)),
                'tracing_number': '718273984321127298',
                'license_id': '7182739812754298',
                'capital_before_raise': '20',
                'outsiders_equity_amount': '0',
                'outsiders_equity_with_stock_right_denial_amount': '0',
                'accumulated_profit_amount': '0',
                'retained_earnings_amount': '0',
                'revaluation_amount': '0',
                'share_premium_amount': '40',
                'market_cap_before_raise': '120',
                'is_revised': False,
            },
        ]

        mocked_capital_raise_registrations_data.return_value = [
            {
                'security_id': ddn_securities[0].enigma_id,
                'registration_date': str(datetime.date(2023, 1, 4)),
                'license_id': 'a-trace-num',
                'is_revised': False,
            }
        ]

        file = SimpleUploadedFile('dara-file2.xlsx', b'file_content')
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:dara-import-requests:dara-import-requests-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            {
                'import_file': file,
                'issuance_nav_per_unit': 1,
                'apply_date': datetime.date(2022, 1, 1),
            },
            format='multipart',
        )
        response_json = response.json()
        response_json.pop('id')
        response_json.pop('created')
        snapshot.assert_match(response_json)

        assert BaseAction.objects.count() == 5
        assert UserNotification.objects.count() == 1

        assert CapitalRaise.objects.count() == 2
        assert CapitalRaise.objects.first().owned_shares_count_before_raise == 100
        assert CapitalRaise.objects.last().owned_shares_count_before_raise == 300

        assert CapitalRaiseRegistration.objects.count() == 1
        assert (
            CapitalRaiseRegistration.objects.first().registered_bonus_shares_count
            == 200
        )

        assert DPS.objects.count() == 1
        assert DPS.objects.first().share_count == 300
        assert DPS.objects.first().dividend_per_share == 1000

    @pytest.mark.django_db()
    @mock.patch(
        'action_importers.dara.excel_importer.DaraExcelImporter._convert_file_to_json'
    )
    def test_portfolioExists_createAPICalled_daraProcessedSuccessfuly(
        self,
        mocked_records,
        mocked_empty_core_meetings_api,
        dara_json_records,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
        mocked_dara_import_on_commit,
    ):
        mocked_records.return_value = dara_json_records
        file = SimpleUploadedFile('dara-file4.xlsx', b'file_content')
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:dara-import-requests:dara-import-requests-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            {
                'import_file': file,
                'issuance_nav_per_unit': 1,
                'apply_date': datetime.date(2024, 1, 1),
            },
            format='multipart',
        )
        response_json = response.json()
        response_json.pop('id')
        response_json.pop('created')
        snapshot.assert_match(response_json)
        assert BaseAction.objects.count() == 20
        assert UserNotification.objects.count() == 1

    @pytest.mark.django_db()
    @mock.patch(
        'action_importers.dara.excel_importer.DaraExcelImporter._convert_file_to_json'
    )
    def test_portfolioExists_createAPIWithDifferentIssuanceNAVPerUnitCalled_daraProcessedSuccessfuly(
        self,
        mocked_records,
        mocked_empty_core_meetings_api,
        dara_json_records,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
        mocked_dara_import_on_commit,
    ):
        mocked_records.return_value = dara_json_records
        file = SimpleUploadedFile('dara-file3.xlsx', b'file_content')
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:dara-import-requests:dara-import-requests-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            {
                'import_file': file,
                'issuance_nav_per_unit': 5,
                'apply_date': datetime.date(2024, 1, 1),
            },
            format='multipart',
        )
        response_json = response.json()
        response_json.pop('id')
        response_json.pop('created')
        snapshot.assert_match(response_json)
        assert BaseAction.objects.count() == 20
        assert UserNotification.objects.count() == 1
