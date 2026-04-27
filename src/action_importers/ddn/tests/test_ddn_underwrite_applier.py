import datetime
from unittest import mock

import pytest
from rest_framework.reverse import reverse

from action_importers.meeting_appliers.underwrite_applier import (
    UnderwriteConversionApplier,
)
from action_importers.trade_import_handler import TradeImportHandler
from action_importers.exceptions import ImporterUnknownError
from actions.buys.models import Buy
from actions.models import ActorChoice, BaseAction
from actions.underwrites.models import UnderwriteConversion


class TestUnderwriteHandler:
    @pytest.mark.django_db()
    def test_ddnTradesCreated_createCorrespondingUnderwrite_createCorrectly(
        self,
        determined_security,
        single_portfolio,
        dps_data_from_core,
        underwrite_security,
        ddn_import_request,
    ):
        Buy.objects.create_manual(
            volume=10_000,
            inoperative_price=2_000,
            total_value=2_000 * 10_000,
            security=underwrite_security,
            datetime=datetime.datetime(2020, 1, 1, 0, 0, 0),
            portfolio=single_portfolio,
        )

        UnderwriteConversionApplier(
            portfolio=single_portfolio,
            securities=[underwrite_security],
            actor=ActorChoice.ANOTHER_ACTION_SIDE_EFFECT,
            tracing_number=ddn_import_request.uuid,
        ).apply()

        assert UnderwriteConversion.objects.count() == 1
        underwrite_ = UnderwriteConversion.objects.first()
        assert underwrite_.actor == ActorChoice.ANOTHER_ACTION_SIDE_EFFECT
        assert underwrite_.volume == 10_000
        assert underwrite_.underwrite_security == underwrite_security
        assert underwrite_.underlying_asset == determined_security
        assert underwrite_.tracing_number == str(ddn_import_request.uuid)

    @mock.patch(
        'action_importers.ddn.excel_importer.DDNExcelImporter._convert_file_to_json'
    )
    @pytest.mark.django_db()
    def test_ddnTradesAndCorrespondingUnderwriteCreated_deleteAPIOnDDNRequestCalled_UnderwriteDeleted(
        self,
        mocked_records,
        determined_security,
        single_portfolio,
        dps_data_from_core,
        underwrite_security,
        ddn_import_request,
        ddn_json_records,
        api_client_with_auth_header,
        broker,
    ):
        mocked_records.return_value = ddn_json_records

        mocked_records.return_value = [
            {
                'security_symbol': underwrite_security.symbol,
                'security_symbol_12chars': '',
                'date_str': '1390/05/26',
                'buy_volume': 10000,
                'sale_volume': 0,
                'buy_average_price': 90,
                'sale_average_price': 0,
                'broker_name': broker.name,
                'broker_csd_code': broker.csd_code,
                'csd_transaction_id': 'IRP12345',
            }
        ]

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()
        assert BaseAction.objects.count() == 2
        assert Buy.objects.count() == 1 and UnderwriteConversion.objects.count() == 1

        api_client_with_auth_header.delete(
            reverse(
                'portfolios:ddn-import-requests:ddn-import-requests-detail',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': ddn_import_request.uuid,
                },
            )
        )
        assert BaseAction.objects.count() == 0

    @mock.patch(
        'action_importers.ddn.excel_importer.DDNExcelImporter._convert_file_to_json'
    )
    @pytest.mark.django_db()
    def test_ddnRequestIsProcessing_failedDueToApplyUnderwrites_noActionCreatedByDDNRequest(
        self,
        mocked_records,
        ddn_securities,
        ddn_import_request,
        dps_data_from_core,
        ddn_json_records,
    ):
        mocked_records.return_value = ddn_json_records
        with pytest.raises(ImporterUnknownError):
            with mock.patch(
                'action_importers.meeting_appliers.underwrite_applier.UnderwriteConversionApplier.apply',
                side_effect=Exception,
            ):
                assert BaseAction.objects.count() == 0
                TradeImportHandler(ddn_import_request).execute()

        assert BaseAction.objects.count() == 0
