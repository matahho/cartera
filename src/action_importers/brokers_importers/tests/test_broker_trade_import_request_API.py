import datetime

import pytest
from unittest import mock

from django.core.files.uploadedfile import SimpleUploadedFile
from model_bakery import baker
from rest_framework.reverse import reverse

from action_importers.brokers_importers.models import (
    BrokerTradeImportRequest,
    SahraSecurityMap,
)
from action_importers.exceptions import ImporterRowErrorWrapper
from action_importers.utils import ImportStatusChoices
from actions.models import BaseAction
from notifications.models import UserNotification


@pytest.fixture()
def mocked_sahra_import_on_commit():
    with mock.patch(
        'action_importers.brokers_importers.models.broker_trade_import_request.transaction.on_commit',
        new=lambda fn: fn(),
    ) as _fixture:
        yield _fixture


class TestBrokerTradeImportRequestAPI:
    @pytest.fixture(autouse=True)
    def setup_sahra_security_map_data(self, django_db_setup, ddn_securities):
        mapping_objs = []
        for security in ddn_securities:
            mapping_objs.append(
                SahraSecurityMap(
                    security_name=security.name,
                    security=security,
                )
            )
        SahraSecurityMap.objects.bulk_create(mapping_objs)
        yield
        SahraSecurityMap.objects.all().delete()

    @pytest.mark.django_db()
    @mock.patch(
        'action_importers.brokers_importers.importers.'
        + 'sahra.excel_importer.SahraTradeExcelImporter._convert_file_to_json'
    )
    def test_noBrokerImportRequestExists_tryToCreateOne_createdCorrectly(
        self,
        mocked_records,
        single_portfolio,
        api_client_with_auth_header,
        snapshot,
        broker,
        sahra_trade_json_records,
        mocked_sahra_import_on_commit,
    ):
        mocked_records.return_value = sahra_trade_json_records
        file = SimpleUploadedFile('ddn-file.xlsx', b'file_content')

        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:broker-imports:broker-trade-import-requests-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            {
                'import_file': file,
                'broker_id': broker.uuid,
            },
            format='multipart',
        )

        response_json = response.json()
        response_json.pop('id')
        response_json.pop('created')
        snapshot.assert_match(response_json)
        assert BaseAction.objects.count() == 10
        assert UserNotification.objects.count() == 1

    @pytest.mark.django_db()
    def test_brokerTradeImportRequestsExists_listAPICalled_allListedWell(
        self,
        sahra_import_request,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
        broker,
    ):
        baker.make(
            'brokers_importers.BrokerTradeImportRequest',
            portfolio=single_portfolio,
            apply_capital_raise=False,
            apply_dps=True,
            uuid='e29311a0-7040-404e-917c-d6338636a423',
            status=ImportStatusChoices.SUCCESS,
            created=datetime.datetime(2023, 1, 1, 12, 12, 12),
            import_file='http://testserver/3bd675c8-5322-405c-b956-c61171f59e23/mock_file_MKC438I.xlsx',
            broker=broker,
        )

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:broker-imports:broker-trade-import-requests-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            )
        )

        snapshot.assert_match(response.json())

    @pytest.mark.django_db
    def test_brokerTradeImportRequestsExists_deleteAPICalled_requestAndAllActionsDeleted(
        self,
        api_client_with_auth_header,
        sahra_import_request,
        dummy_action,
        single_portfolio,
        snapshot,
    ):
        dummy_action.tracing_number = sahra_import_request.uuid
        dummy_action.set_actor('manual')
        dummy_action.save()

        assert BaseAction.objects.count() == 1
        assert BrokerTradeImportRequest.objects.count() == 1

        response = api_client_with_auth_header.delete(
            reverse(
                'portfolios:broker-imports:broker-trade-import-requests-detail',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': sahra_import_request.uuid,
                },
            )
        )
        snapshot.assert_match(response.content)
        assert response.status_code == 204
        assert BaseAction.objects.count() == 0
        assert BrokerTradeImportRequest.objects.count() == 0

    @pytest.mark.django_db
    def test_brokerTradeImportRequestExists_getAPICalled_correctResponseReturned(
        self,
        sahra_import_request,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:broker-imports:broker-trade-import-requests-detail',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': sahra_import_request.uuid,
                },
            )
        )
        snapshot.assert_match(response.json())
        assert response.status_code == 200

    @pytest.mark.django_db()
    def test_brokerTradeImportRequestWithErrorsExists_getAPICalled_errorsReturned(
        self,
        sahra_import_request,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        sahra_import_request.error_message = (
            f'{ImporterRowErrorWrapper.MESSAGE_PREFIX} 1: shit happened.'
            f'\n{ImporterRowErrorWrapper.MESSAGE_PREFIX} 2: dafuq is this?!'
            f'\nStupid Non Row Error.'
        )
        sahra_import_request.save()

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:broker-imports:broker-trade-import-requests-detail',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': sahra_import_request.uuid,
                },
            )
        )
        snapshot.assert_match(response.json())
        assert response.status_code == 200

    @pytest.mark.django_db()
    @mock.patch(
        'action_importers.brokers_importers.importers.'
        + 'sahra.excel_importer.SahraTradeExcelImporter._convert_file_to_json'
    )
    def test_noBrokerImportRequestExists_tryToCreateOneWithBrokerThatHasNoOMS_failedInAPILevel(
        self,
        mocked_records,
        single_portfolio,
        api_client_with_auth_header,
        snapshot,
        broker_without_oms,
        sahra_trade_json_records,
        mocked_sahra_import_on_commit,
    ):
        assert BrokerTradeImportRequest.objects.count() == 0
        mocked_records.return_value = sahra_trade_json_records
        file = SimpleUploadedFile('ddn-file.xlsx', b'file_content')

        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:broker-imports:broker-trade-import-requests-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            {
                'import_file': file,
                'broker_id': broker_without_oms.uuid,
            },
            format='multipart',
        )

        snapshot.assert_match(response.json())
        assert response.status_code == 400
        assert BrokerTradeImportRequest.objects.count() == 0

    @pytest.mark.django_db()
    @mock.patch(
        'action_importers.brokers_importers.importers.'
        + 'sahra.excel_importer.SahraTradeExcelImporter._convert_file_to_json'
    )
    def test_noBrokerImportRequestExists_wrongBrokerIDIsCalled_properErrorRaised(
        self,
        mocked_records,
        single_portfolio,
        api_client_with_auth_header,
        snapshot,
        broker_without_oms,
        sahra_trade_json_records,
        mocked_sahra_import_on_commit,
    ):
        assert BrokerTradeImportRequest.objects.count() == 0
        mocked_records.return_value = sahra_trade_json_records
        file = SimpleUploadedFile('ddn-file.xlsx', b'file_content')

        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:broker-imports:broker-trade-import-requests-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            {
                'import_file': file,
                'broker_id': '12233344445555566666677777777',
            },
            format='multipart',
        )

        snapshot.assert_match(response.json())
        assert response.status_code == 400
        assert BrokerTradeImportRequest.objects.count() == 0
