import datetime
from unittest import mock

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from model_bakery import baker
from rest_framework.reverse import reverse

from action_importers.exceptions import ImporterRowErrorWrapper
from action_importers.ddn.models import (
    ImportStatusChoices,
    DDNImportRequest,
)
from actions.models import BaseAction
from notifications.models import UserNotification


@pytest.fixture()
def mocked_ddn_import_on_commit():
    with mock.patch(
        'action_importers.ddn.models.transaction.on_commit',
        new=lambda fn: fn(),
    ) as _fixture:
        yield _fixture


class TestDDNImportRequestAPI:
    @pytest.mark.django_db
    def test_ddnRequestExists_listAPICalled_correctResponseReturned(
        self,
        ddn_import_request,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        baker.make(
            'ddn.DDNImportRequest',
            portfolio=single_portfolio,
            apply_capital_raise=False,
            apply_dps=False,
            uuid='c502ded7-7b1f-4e12-8350-542f022ce128',
            status=ImportStatusChoices.SUCCESS,
            created=datetime.datetime(2024, 1, 1, 12, 12, 15),
            import_file='http://testserver/f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff/mock_file.xlsx',
        )
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:ddn-import-requests:ddn-import-requests-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            )
        )
        snapshot.assert_match(response.content)

    @pytest.mark.django_db
    def test_ddnRequestExists_deleteAPICalled_requestAndAllActionsDeleted(
        self,
        api_client_with_auth_header,
        dummy_action,
        single_portfolio,
        snapshot,
    ):
        ddn = baker.make(
            'ddn.DDNImportRequest',
            portfolio=single_portfolio,
            apply_capital_raise=False,
            apply_dps=False,
            uuid='c502ded7-7b1f-4e12-8350-542f022ce128',
            status=ImportStatusChoices.SUCCESS,
            created=datetime.datetime(2024, 1, 1, 12, 12, 15),
            import_file='http://testserver/f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff/mock_file.xlsx',
        )
        dummy_action.tracing_number = ddn.uuid
        dummy_action.set_actor('manual')
        dummy_action.save()

        assert BaseAction.objects.count() == 1
        assert DDNImportRequest.objects.count() == 1

        response = api_client_with_auth_header.delete(
            reverse(
                'portfolios:ddn-import-requests:ddn-import-requests-detail',
                kwargs={'portfolio_uuid': single_portfolio.uuid, 'uuid': ddn.uuid},
            )
        )
        snapshot.assert_match(response.content)
        assert BaseAction.objects.count() == 0
        assert DDNImportRequest.objects.count() == 0

    @pytest.mark.django_db
    def test_ddnRequestExists_getAPICalled_correctResponseReturned(
        self,
        ddn_import_request,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:ddn-import-requests:ddn-import-requests-detail',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': ddn_import_request.uuid,
                },
            )
        )
        snapshot.assert_match(response.content)

    @pytest.mark.django_db
    def test_ddnRequestWithErrorExists_getAPICalled_correctResponseReturned(
        self,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        ddn = baker.make(
            'ddn.DDNImportRequest',
            portfolio=single_portfolio,
            uuid='c502ded7-7b1f-4e12-8350-542f022ce118',
            status=ImportStatusChoices.FAIL,
            apply_capital_raise=False,
            apply_dps=False,
            created=datetime.datetime(2024, 1, 1, 12, 12, 12),
            import_file='http://testserver/f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff/mock_file_213.xlsx',
            error_message=f'{ImporterRowErrorWrapper.MESSAGE_PREFIX} 1: shit happened.'
            f'\n{ImporterRowErrorWrapper.MESSAGE_PREFIX} 2: dafuq is this?!\nStupid Non Row Error.',
        )
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:ddn-import-requests:ddn-import-requests-detail',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': ddn.uuid,
                },
            )
        )
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioExists_createAPICalled_requestCreatedSuccessfuly(
        self,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        file = SimpleUploadedFile('ddn-file.xlsx', b'file_content')
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:ddn-import-requests:ddn-import-requests-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            {
                'import_file': file,
            },
            format='multipart',
        )
        response_json = response.json()
        response_json.pop('id')
        response_json.pop('created')
        snapshot.assert_match(response_json)

    @pytest.mark.django_db
    def test_portfolioExists_createAPICalledWithWrongFileExtension_errorRaised(
        self,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        file = SimpleUploadedFile('ddn-file.mp4', b'file_content')
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:ddn-import-requests:ddn-import-requests-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            {
                'import_file': file,
            },
            format='multipart',
        )
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    @mock.patch(
        'action_importers.ddn.excel_importer.DDNExcelImporter._convert_file_to_json'
    )
    def test_portfolioExists_createAPICalled_ddnProcessedSuccessfuly(
        self,
        mocked_records,
        ddn_json_records,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
        mocked_ddn_import_on_commit,
    ):
        mocked_records.return_value = ddn_json_records
        file = SimpleUploadedFile('ddn-file2.xlsx', b'file_content')
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:ddn-import-requests:ddn-import-requests-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            {
                'import_file': file,
            },
            format='multipart',
        )
        response_json = response.json()
        response_json.pop('id')
        response_json.pop('created')
        snapshot.assert_match(response_json)
        assert BaseAction.objects.count() == 20
        assert UserNotification.objects.count() == 1

    @pytest.mark.django_db
    def test_ddnRequestWithWarningsExists_getAPICalled_correctResponseReturned(
        self,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        ddn = baker.make(
            'ddn.DDNImportRequest',
            portfolio=single_portfolio,
            uuid='c502ded7-7b1f-4e12-8350-542f022ce118',
            status=ImportStatusChoices.SUCCESS,
            apply_capital_raise=False,
            apply_dps=False,
            created=datetime.datetime(2024, 1, 1, 12, 12, 12),
            import_file='http://testserver/f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff/mock_file_213.xlsx',
            warning_message=f'{ImporterRowErrorWrapper.MESSAGE_PREFIX} 1: shit happened.'
            f'\n{ImporterRowErrorWrapper.MESSAGE_PREFIX} 2: dafuq is this?!\nStupid Non Row Error.',
        )
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:ddn-import-requests:ddn-import-requests-detail',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': ddn.uuid,
                },
            )
        )
        snapshot.assert_match(response.content)

    @pytest.mark.django_db
    def test_ddnRequestWithWarningsExists_listAPICalled_hasWarningFieldIsTrue(
        self,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        baker.make(
            'ddn.DDNImportRequest',
            portfolio=single_portfolio,
            uuid='c502ded7-7b1f-4e12-8350-542f022ce118',
            status=ImportStatusChoices.SUCCESS,
            apply_capital_raise=False,
            apply_dps=False,
            created=datetime.datetime(2024, 1, 1, 12, 12, 12),
            import_file='http://testserver/f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff/mock_file_213.xlsx',
            warning_message=f'{ImporterRowErrorWrapper.MESSAGE_PREFIX} 1: shit happened.'
            f'\n{ImporterRowErrorWrapper.MESSAGE_PREFIX} 2: dafuq is this?!\nStupid Non Row Error.',
        )
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:ddn-import-requests:ddn-import-requests-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            )
        )
        snapshot.assert_match(response.content)
        assert response.json()[0].get('has_warning') is True
