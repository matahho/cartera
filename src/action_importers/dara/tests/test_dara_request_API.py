import datetime
from unittest import mock

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from model_bakery import baker
from rest_framework.reverse import reverse

from action_importers.exceptions import ImporterRowErrorWrapper
from action_importers.dara.models import ImportStatusChoices, DaraImportRequest
from actions.models import BaseAction
from notifications.models import PortfolioNotification


@pytest.fixture()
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
        'action_importers.dara.dara_excel_importer.DaraExcelImporter._convert_file_to_json'
    )
    def test_portfolioExists_createAPICalled_daraProcessedSuccessfuly(
        self,
        mocked_records,
        dara_json_records,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
        mocked_dara_import_on_commit,
    ):
        mocked_records.return_value = dara_json_records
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
                'apply_date': datetime.date(2024, 1, 1),
            },
            format='multipart',
        )
        response_json = response.json()
        response_json.pop('id')
        response_json.pop('created')
        snapshot.assert_match(response_json)
        assert BaseAction.objects.count() == 20
        assert PortfolioNotification.objects.count() == 1

    @pytest.mark.django_db()
    @mock.patch(
        'action_importers.dara.dara_excel_importer.DaraExcelImporter._convert_file_to_json'
    )
    def test_portfolioExists_createAPIWithDifferentIssuanceNAVPerUnitCalled_daraProcessedSuccessfuly(
        self,
        mocked_records,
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
        assert PortfolioNotification.objects.count() == 1
