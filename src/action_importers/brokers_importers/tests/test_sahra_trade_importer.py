import zoneinfo
from datetime import datetime
from unittest import mock

import pytest

from action_importers.brokers_importers.importers.sahra.excel_importer import (
    SAHRA_RESIDUE_DESCRIPTION_TOKEN,
    SAHRA_SUM_ROW_DESCRIPTION_TOKEN,
    SAHRA_STOCK_DESCRIPTION_TOKEN,
    SAHRA_COMPANY_DESCRIPTION_TOKEN,
    SAHRA_ETF_DESCRIPTION_TOKEN,
)
from action_importers.brokers_importers.models import SahraSecurityMap
from action_importers.trade_import_handler import TradeImportHandler
from action_importers.utils import ImportStatusChoices
from actions.buys.models import Buy
from actions.capital_raise.models import CapitalRaise, CapitalRaiseRegistration
from actions.dps.models import DPS
from actions.models import BaseAction
from actions.sales.models import Sale
from notifications.models import UserNotification
from securities.models.underwrite_details import UnderwriteDetails
from securities.security_aggregation import SecurityAggregation


@pytest.mark.usefixtures('sahra_security_map')
@mock.patch(
    'action_importers.brokers_importers.importers.sahra.excel_importer.SahraTradeExcelImporter._convert_file_to_json'
)
class TestSahraTradeImporter:
    @pytest.mark.django_db()
    def test_noActionExists_sahraTradeExcelIsProsseced_allActionsCreatedCorrectly(
        self,
        mocked_records,
        sahra_import_request,
        sahra_trade_json_records,
    ):
        mocked_records.return_value = sahra_trade_json_records

        assert BaseAction.objects.count() == 0

        TradeImportHandler(sahra_import_request).execute()

        assert BaseAction.objects.count() == 10
        assert Buy.objects.count() == 5
        assert Sale.objects.count() == 5

        for buy_ in Buy.objects.all():
            assert buy_.datetime == datetime(
                2026, 2, 14, 8, 0, 0, tzinfo=zoneinfo.ZoneInfo('Asia/Tehran')
            )
        for sale_ in Sale.objects.all():
            assert sale_.datetime == datetime(
                2026, 2, 14, 12, 0, 0, tzinfo=zoneinfo.ZoneInfo('Asia/Tehran')
            )

    @pytest.mark.django_db()
    def test_sahraTradeImportRequestExists_ExecutedCorrectly_successNotificationCreated(
        self,
        mocked_records,
        sahra_import_request,
        ddn_securities,
        sahra_trade_json_records,
        snapshot,
        single_portfolio_multiple_users,
    ):
        assert UserNotification.objects.count() == 0
        mocked_records.return_value = sahra_trade_json_records

        TradeImportHandler(sahra_import_request).execute()
        notif = UserNotification.objects.filter(
            portfolio=sahra_import_request.portfolio
        ).first()

        snapshot.assert_match(notif.content)

        user_notifications = UserNotification.objects.filter(
            portfolio=sahra_import_request.portfolio
        )
        for user in single_portfolio_multiple_users:
            assert user_notifications.filter(user=user).count() == 1

    @pytest.mark.django_db()
    def test_sahraTradeImportReqExists_invalidDateStrFormatProcessed_dataFailureNotificationReturned(
        self,
        mocked_records,
        sahra_import_request,
        ddn_securities,
        sahra_trade_json_records,
        snapshot,
    ):
        sahra_trade_json_records[0]['date_str'] = '1405-12-10'
        mocked_records.return_value = sahra_trade_json_records

        TradeImportHandler(sahra_import_request).execute()

        sahra_import_request.refresh_from_db()
        snapshot.assert_match(sahra_import_request.error_message)

        notifications = UserNotification.objects.filter(
            portfolio=sahra_import_request.portfolio
        )

        assert notifications.count() == 1
        snapshot.assert_match(notifications[0].content)

    @pytest.mark.django_db()
    def test_sahraTradeImportReqExists_invalidDebtorCreditorDataProcessed_properFailureNotificationReturned(
        self,
        mocked_records,
        sahra_import_request,
        sahra_trade_json_records,
        ddn_securities,
        snapshot,
    ):
        sahra_trade_json_records[0]['creditor'] = 0
        sahra_trade_json_records[0]['debtor'] = 0

        mocked_records.return_value = sahra_trade_json_records

        TradeImportHandler(sahra_import_request).execute()

        sahra_import_request.refresh_from_db()
        snapshot.assert_match(sahra_import_request.error_message)

    @pytest.mark.django_db()
    def test_noActionExists_sahraTradeExcelIsProsseced_actionsBrokersAreAssignedCorrectly(
        self,
        mocked_records,
        sahra_import_request,
        sahra_trade_json_records,
        brokers,
    ):
        mocked_records.return_value = sahra_trade_json_records

        sahra_import_request.broker_id = brokers[2].id
        sahra_import_request.save()
        sahra_import_request.refresh_from_db()

        assert BaseAction.objects.count() == 0

        TradeImportHandler(sahra_import_request).execute()

        assert BaseAction.objects.count() == 10
        assert Buy.objects.count() == 5
        assert Sale.objects.count() == 5

        for buy_ in Buy.objects.all():
            assert buy_.broker_id == brokers[2].id
        for sale_ in Sale.objects.all():
            assert sale_.broker_id == brokers[2].id

    @pytest.mark.django_db()
    def test_sahraDataWithInvalidSecuritiesNameExists_processImporter_mulipleErrorRaised(
        self,
        mocked_records,
        sahra_import_request,
        sahra_trade_json_records,
        snapshot,
    ):
        modified_records = []
        for item in sahra_trade_json_records:
            item_copy = item.copy()
            description = item_copy['description']
            description = description.replace('Akhaber', 'random-wrong-sec1')
            description = description.replace('Asia', 'random-wrong-sec2')
            description = description.replace('Shapna', 'random-wrong-sec3')
            item_copy['description'] = description
            modified_records.append(item_copy)

        mocked_records.return_value = modified_records

        assert BaseAction.objects.count() == 0

        TradeImportHandler(sahra_import_request).execute()

        sahra_import_request.refresh_from_db()
        assert sahra_import_request.status == ImportStatusChoices.FAIL
        assert BaseAction.objects.count() == 0

        snapshot.assert_match(sahra_import_request.error_message)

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
    def test_SahraBrokerTradeImporterExist_underwriteAndCRAndDPSExists_meetingsAreAppliedCorrectlyAlongsideWithImporter(
        self,
        mocked_dps_data,
        mocked_capital_raises_data,
        mocked_capital_raise_registration_data,
        mocked_records,
        ddn_securities,
        sahra_import_request,
        dps_data_from_core,
        capital_raise_data_from_core,
        capital_raise_registration_data_from_core,
        broker,
        determined_security,
    ):
        sahra_import_request.apply_dps = True
        sahra_import_request.apply_capital_raise = True

        mocked_dps_data.return_value = dps_data_from_core
        mocked_capital_raises_data.return_value = capital_raise_data_from_core
        mocked_capital_raise_registration_data.return_value = (
            capital_raise_registration_data_from_core
        )

        UnderwriteDetails.objects.create(
            security=determined_security,
            underlying_asset=ddn_securities[0],
            conversion_date=datetime(2022, 6, 1, 12, 0),
        )
        mocked_records.return_value = [
            {
                'date_str': '1398/05/26',
                'description': f'خريد 1,000   {determined_security.name}+xxs  متوسط  50 ريال ',
                'debtor': 50_000,
                'creditor': 0,
            }
        ]

        assert BaseAction.objects.count() == 0
        TradeImportHandler(sahra_import_request).execute()
        assert BaseAction.objects.count() == 5

        assert Buy.objects.count() == 1
        assert UnderwriteDetails.objects.count() == 1

        assert CapitalRaise.objects.count() == 1
        assert CapitalRaise.objects.first().owned_shares_count_before_raise == 1000

        assert CapitalRaiseRegistration.objects.count() == 1
        assert (
            CapitalRaiseRegistration.objects.first().registered_bonus_shares_count
            == 666
        )

        assert DPS.objects.count() == 1
        assert DPS.objects.first().share_count == 1666

        assert (
            SecurityAggregation.get_total_shares_count_of_a_security(
                security=ddn_securities[0],
                filter_kwargs={
                    'portfolio': sahra_import_request.portfolio,
                },
            )
            == 1666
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
    def test_importRequestWithSkipRowsExists_importRequestExecuted_rowsSkippedProperly(
        self,
        mocked_dps_data,
        mocked_capital_raises_data,
        mocked_capital_raise_registration_data,
        mocked_records,
        ddn_securities,
        sahra_import_request,
        dps_data_from_core,
        capital_raise_data_from_core,
        capital_raise_registration_data_from_core,
        broker,
        determined_security,
    ):
        sahra_import_request.apply_dps = True
        sahra_import_request.apply_capital_raise = True

        mocked_dps_data.return_value = dps_data_from_core
        mocked_capital_raises_data.return_value = capital_raise_data_from_core
        mocked_capital_raise_registration_data.return_value = (
            capital_raise_registration_data_from_core
        )

        UnderwriteDetails.objects.create(
            security=determined_security,
            underlying_asset=ddn_securities[0],
            conversion_date=datetime(2022, 6, 1, 12, 0),
        )
        mocked_records.return_value = [
            {
                'date_str': '-',
                'description': f' {SAHRA_RESIDUE_DESCRIPTION_TOKEN} ',
                'debtor': '',
                'creditor': '',
            },
            {
                'date_str': '1398/05/26',
                'description': f'خريد 1,000   {determined_security.name}+xxs  متوسط  50 ريال ',
                'debtor': 50_000,
                'creditor': 0,
            },
            {
                'date_str': f' {SAHRA_SUM_ROW_DESCRIPTION_TOKEN}',
                'description': ' ',
                'debtor': 20_000_000_000,
                'creditor': -50_000_000_000,
            },
        ]

        assert BaseAction.objects.count() == 0
        TradeImportHandler(sahra_import_request).execute()
        assert BaseAction.objects.count() == 5

        assert Buy.objects.count() == 1
        assert UnderwriteDetails.objects.count() == 1

        assert CapitalRaise.objects.count() == 1
        assert CapitalRaise.objects.first().owned_shares_count_before_raise == 1000

        assert CapitalRaiseRegistration.objects.count() == 1
        assert (
            CapitalRaiseRegistration.objects.first().registered_bonus_shares_count
            == 666
        )

        assert DPS.objects.count() == 1
        assert DPS.objects.first().share_count == 1666

        assert (
            SecurityAggregation.get_total_shares_count_of_a_security(
                security=ddn_securities[0],
                filter_kwargs={
                    'portfolio': sahra_import_request.portfolio,
                },
            )
            == 1666
        )

    @pytest.mark.django_db()
    def test_sahraImportRequestExists_fundDescriptionExists_tradeCreatedCorrectly(
        self,
        mocked_records,
        sahra_import_request,
        sahra_fund_json_records,
    ):
        mocked_records.return_value = sahra_fund_json_records

        assert BaseAction.objects.count() == 0

        TradeImportHandler(sahra_import_request).execute()

        assert BaseAction.objects.count() == 3
        assert Buy.objects.count() == 1
        assert Sale.objects.count() == 2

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
    def test_importRequestWithWrongDescriptionExists_importRequestExecuted_rowsSkippedAndWarningAddedProperly(
        self,
        mocked_dps_data,
        mocked_capital_raises_data,
        mocked_capital_raise_registration_data,
        mocked_records,
        ddn_securities,
        sahra_import_request,
        dps_data_from_core,
        capital_raise_data_from_core,
        capital_raise_registration_data_from_core,
        broker,
        determined_security,
        snapshot,
    ):
        sahra_import_request.apply_dps = True
        sahra_import_request.apply_capital_raise = True

        mocked_dps_data.return_value = dps_data_from_core
        mocked_capital_raises_data.return_value = capital_raise_data_from_core
        mocked_capital_raise_registration_data.return_value = (
            capital_raise_registration_data_from_core
        )

        UnderwriteDetails.objects.create(
            security=determined_security,
            underlying_asset=ddn_securities[0],
            conversion_date=datetime(2022, 6, 1, 12, 0),
        )
        mocked_records.return_value = [
            {
                'date_str': '-',
                'description': f' {SAHRA_RESIDUE_DESCRIPTION_TOKEN} ',
                'debtor': '',
                'creditor': '',
            },
            {
                'date_str': '1398/05/26',
                'description': f'خريد 1,000   {determined_security.name}+xxs  متوسط  50 ريال ',
                'debtor': 50_000,
                'creditor': 0,
            },
            {
                'date_str': '1398/05/26',
                'description': 'Wrong wrong description',
                'debtor': 50_000,
                'creditor': 0,
            },
            {
                'date_str': f' {SAHRA_SUM_ROW_DESCRIPTION_TOKEN}',
                'description': ' ',
                'debtor': 20_000_000_000,
                'creditor': -50_000_000_000,
            },
        ]

        assert BaseAction.objects.count() == 0
        TradeImportHandler(sahra_import_request).execute()
        assert BaseAction.objects.count() == 5

        assert Buy.objects.count() == 1
        assert UnderwriteDetails.objects.count() == 1

        assert CapitalRaise.objects.count() == 1
        assert CapitalRaise.objects.first().owned_shares_count_before_raise == 1000

        assert CapitalRaiseRegistration.objects.count() == 1
        assert (
            CapitalRaiseRegistration.objects.first().registered_bonus_shares_count
            == 666
        )

        assert DPS.objects.count() == 1
        assert DPS.objects.first().share_count == 1666

        assert (
            SecurityAggregation.get_total_shares_count_of_a_security(
                security=ddn_securities[0],
                filter_kwargs={
                    'portfolio': sahra_import_request.portfolio,
                },
            )
            == 1666
        )

        sahra_import_request.refresh_from_db()
        snapshot.assert_match(sahra_import_request.warning_message)

    @pytest.mark.django_db()
    def test_noActionExists_sahraTradeExcelIsProsseced_securitiesAreFoundBySecurityRepositortyInsteadOfSahraMapping(
        self,
        mocked_records,
        sahra_import_request,
        sahra_trade_json_records_without_normalized_security_names,
        ddn_securities,
    ):
        SahraSecurityMap.objects.all().delete()
        mocked_records.return_value = (
            sahra_trade_json_records_without_normalized_security_names
        )

        assert BaseAction.objects.count() == 0
        assert SahraSecurityMap.objects.count() == 0

        TradeImportHandler(sahra_import_request).execute()

        assert BaseAction.objects.count() == 10
        assert Buy.objects.count() == 5
        assert Sale.objects.count() == 5

        for buy_ in Buy.objects.all():
            assert buy_.datetime == datetime(
                2026, 2, 14, 8, 0, 0, tzinfo=zoneinfo.ZoneInfo('Asia/Tehran')
            )
        for sale_ in Sale.objects.all():
            assert sale_.datetime == datetime(
                2026, 2, 14, 12, 0, 0, tzinfo=zoneinfo.ZoneInfo('Asia/Tehran')
            )

    @pytest.mark.django_db()
    def test_noActionExists_sahraTradeExcelIsProsseced_securitiesNameNoramlizerWorkedCorrectly(
        self,
        mocked_records,
        sahra_import_request,
        sahra_trade_json_records_without_normalized_security_names,
        ddn_securities,
    ):
        SahraSecurityMap.objects.all().delete()
        for row in sahra_trade_json_records_without_normalized_security_names:
            row['description'] = row['description'].replace(
                ddn_securities[0].name,
                ddn_securities[0].name
                + SAHRA_ETF_DESCRIPTION_TOKEN
                + SAHRA_STOCK_DESCRIPTION_TOKEN
                + SAHRA_COMPANY_DESCRIPTION_TOKEN,
            )

        mocked_records.return_value = (
            sahra_trade_json_records_without_normalized_security_names
        )

        assert BaseAction.objects.count() == 0
        assert SahraSecurityMap.objects.count() == 0

        TradeImportHandler(sahra_import_request).execute()

        assert BaseAction.objects.count() == 10
        assert Buy.objects.count() == 5
        assert Sale.objects.count() == 5

        for buy_ in Buy.objects.all():
            assert buy_.datetime == datetime(
                2026, 2, 14, 8, 0, 0, tzinfo=zoneinfo.ZoneInfo('Asia/Tehran')
            )
        for sale_ in Sale.objects.all():
            assert sale_.datetime == datetime(
                2026, 2, 14, 12, 0, 0, tzinfo=zoneinfo.ZoneInfo('Asia/Tehran')
            )
