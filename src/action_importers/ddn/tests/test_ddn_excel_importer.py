import zoneinfo
from datetime import datetime, date
from unittest import mock

import jdatetime
import pytest
from django.db.models import Sum
from model_bakery import baker

from action_importers.ddn.action_creation_strategy.ddn_option_settlement_creation_strategy import (
    _OptionSettlementDataExtractor,
)
from action_importers.ddn.models import ImportStatusChoices
from action_importers.exceptions import (
    DuplicateImportRequestError,
    ImporterUnknownError,
)
from action_importers.trade_import_handler import TradeImportHandler
from actions.buys.models import Buy
from actions.capital_raise.models import CapitalRaise, CapitalRaiseRegistration
from actions.dps.models import DPS
from actions.models import BaseAction, ActionTypeChoice, TradeTypeChoices
from actions.option_settlements.models import OptionSettlement
from actions.sales.models import Sale
from brokers.default_broker import get_default_broker
from brokers.models import Broker
from commissions.cashbacks.models import Cashback
from commissions.cashbacks.repository import CashbackRepository
from commissions.commission_calculator import (
    CommissionCalculatorWithCache,
)
from commissions.models import TradeCommission
from notifications.models import UserNotification
from portfolios.preferences_utils import get_portfolio_preferences
from securities.models import Security
from securities.models.market_change_log import MarketChoice
from securities.models.option_details import OptionTypeChoices
from securities.models.security import SecurityTypeChoices
from securities.models.underwrite_details import UnderwriteDetails
from securities.repository import SecurityRepository
from securities.security_aggregation import SecurityAggregation


@mock.patch(
    'action_importers.ddn.excel_importer.DDNExcelImporter._convert_file_to_json'
)
class TestDDNExcelImporter:

    @pytest.mark.django_db()
    def test_noActionExists_importActionsUsingDDNimporter_allCreatedCorrectly(
        self,
        mocked_records,
        ddn_import_request,
        ddn_securities,
        ddn_json_records,
        commissions,
    ):
        mocked_records.return_value = ddn_json_records

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()

        assert BaseAction.objects.count() == 20
        assert Buy.objects.count() == 10
        assert Sale.objects.count() == 10

    @pytest.mark.django_db()
    def test_noActionExists_importActionsUsingDDNimporterWithOptionSecurity_optionValueIsMultipliedByContractSize(
        self,
        mocked_records,
        ddn_import_request,
        ddn_securities,
        ddn_json_records_with_option,
        commissions,
    ):
        mocked_records.return_value = ddn_json_records_with_option
        TradeImportHandler(ddn_import_request).execute()

        assert BaseAction.objects.count() == 40
        assert Buy.objects.count() == 20
        assert Sale.objects.count() == 20

        for buy_ in Buy.objects.all():
            assert buy_.datetime == datetime(
                2019, 8, 17, 8, 0, 0, tzinfo=zoneinfo.ZoneInfo('Asia/Tehran')
            )
        for sale_ in Sale.objects.all():
            assert sale_.datetime == datetime(
                2019, 8, 17, 12, 0, 0, tzinfo=zoneinfo.ZoneInfo('Asia/Tehran')
            )

        assert Buy.objects.filter(security=ddn_securities[0]).aggregate(
            total=Sum('total_value')
        )['total'] == int(20 * 50 * 100 * 2_000 * (1 + 0.00103))
        assert Sale.objects.filter(security=ddn_securities[0]).aggregate(
            total=Sum('total_value')
        )['total'] == int(20 * 100 * 40 * 2_000 * (1 - 0.00103))

    @pytest.mark.django_db()
    def test_ddnRequestExists_ddnExecutedCorrectly_successNotificationCreated(
        self,
        mocked_records,
        ddn_import_request,
        ddn_securities,
        ddn_json_records,
        snapshot,
        commissions,
        single_portfolio,
        single_portfolio_multiple_users,
    ):
        assert UserNotification.objects.count() == 0
        mocked_records.return_value = ddn_json_records

        TradeImportHandler(ddn_import_request).execute()
        notif = UserNotification.objects.filter(
            portfolio=ddn_import_request.portfolio
        ).first()
        snapshot.assert_match(notif.content)

        user_notifications = UserNotification.objects.filter(
            portfolio=ddn_import_request.portfolio
        )
        for user in single_portfolio_multiple_users:
            assert user_notifications.filter(user=user).count() == 1

    @pytest.mark.django_db()
    def test_ddnRequestExists_ddnExecutionFails_failNotificationCreated(
        self,
        mocked_records,
        ddn_import_request,
        ddn_securities,
        ddn_json_records,
        snapshot,
        commissions,
        single_portfolio,
        single_portfolio_multiple_users,
    ):
        assert UserNotification.objects.count() == 0
        mocked_records.return_value = ddn_json_records
        mocked_records.return_value[5]['security_symbol_12chars'] = ''
        mocked_records.return_value[5]['security_symbol'] = 'Random'

        TradeImportHandler(ddn_import_request).execute()

        notif = UserNotification.objects.filter(
            portfolio=ddn_import_request.portfolio
        ).first()
        snapshot.assert_match(notif.content)

        user_notifications = UserNotification.objects.filter(
            portfolio=ddn_import_request.portfolio
        )
        for user in single_portfolio_multiple_users:
            assert user_notifications.filter(user=user).count() == 1

    @pytest.mark.django_db()
    def test_someActionsCreatedUsingDDNImporter_tryToDeleteAllInABlink_deletedCorrectlyUsingTracingNumber(
        self,
        mocked_records,
        single_portfolio,
        ddn_import_request,
        ddn_securities,
        ddn_json_records,
        commissions,
    ):
        mocked_records.return_value = ddn_json_records

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()

        assert BaseAction.objects.count() == 20
        assert Buy.objects.count() == 10
        assert Sale.objects.count() == 10
        Buy.objects.create_manual(
            total_value=1000,
            inoperative_price=100,
            volume=10,
            datetime=datetime(2020, 1, 1),
            security=Security.objects.first(),
            portfolio=single_portfolio,
        )

        BaseAction.objects.filter(tracing_number=ddn_import_request.uuid).delete()
        assert BaseAction.objects.count() == 1

    @pytest.mark.django_db()
    def test_noActionExists_importActionsUsingDDNimporterWithNoSecuritySymbol12CharsAndWrongSymbol_noActionCreated(
        self,
        mocked_records,
        ddn_import_request,
        ddn_securities,
        ddn_json_records,
        snapshot,
        commissions,
    ):
        mocked_records.return_value = ddn_json_records
        mocked_records.return_value[5]['security_symbol_12chars'] = ''
        mocked_records.return_value[5]['security_symbol'] = 'Random'

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()

        assert BaseAction.objects.count() == 0
        snapshot.assert_match(ddn_import_request.error_message)

    @pytest.mark.django_db()
    def test_noActionExists_importActionsUsingDDNimporterWithInvalidSecuritySymbol12charsAndValidSymbol_allCreated(
        self,
        mocked_records,
        ddn_import_request,
        ddn_securities,
        ddn_json_records,
        commissions,
    ):
        mocked_records.return_value = ddn_json_records
        mocked_records.return_value[5]['security_symbol_12chars'] = 'Random-ISIN'

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()

        assert BaseAction.objects.count() == 20

    @pytest.mark.django_db()
    def test_noActionExists_importActionsUsingDDNimporterWithInvalidSecuritySymbolAndValidSymbol12Chars_allCreated(
        self,
        mocked_records,
        ddn_import_request,
        ddn_securities,
        ddn_json_records,
        commissions,
    ):
        mocked_records.return_value = ddn_json_records
        mocked_records.return_value[5]['security_symbol'] = 'Just-A-random-Symbol'

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()

        assert BaseAction.objects.count() == 20

    @pytest.mark.django_db()
    def test_noActionExists_importActionsUsingDDNimporterWithInvalidDate_noActionCreated(
        self,
        mocked_records,
        ddn_import_request,
        ddn_securities,
        ddn_json_records,
        snapshot,
        commissions,
    ):
        mocked_records.return_value = ddn_json_records
        mocked_records.return_value[5]['date_str'] = '1399.11.1'

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()

        assert BaseAction.objects.count() == 0
        snapshot.assert_match(ddn_import_request.error_message)

    @pytest.mark.django_db()
    def test_noActionExists_importActionsUsingDDNimporterWithInvalidDate_noActionCreated2(
        self,
        mocked_records,
        ddn_import_request,
        ddn_securities,
        ddn_json_records,
        snapshot,
        commissions,
    ):
        mocked_records.return_value = ddn_json_records
        mocked_records.return_value[5]['date_str'] = '1399'

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()

        assert BaseAction.objects.count() == 0
        snapshot.assert_match(ddn_import_request.error_message)

    @pytest.mark.django_db()
    def test_noActionExists_importActionsUsingDDNimporterWithWrongVolume_noActionCreated(
        self,
        mocked_records,
        ddn_import_request,
        ddn_securities,
        ddn_json_records,
        snapshot,
        commissions,
    ):
        mocked_records.return_value = ddn_json_records
        mocked_records.return_value[5]['buy_volume'] = 0
        mocked_records.return_value[5]['sale_volume'] = 0

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()

        assert BaseAction.objects.count() == 0
        snapshot.assert_match(ddn_import_request.error_message)

    @pytest.mark.django_db()
    def test_noActionExists_importActionsUsingDDNimporterWithWrongPrice_noActionCreated(
        self,
        mocked_records,
        ddn_import_request,
        ddn_securities,
        ddn_json_records,
        snapshot,
        commissions,
    ):
        mocked_records.return_value = ddn_json_records
        mocked_records.return_value[5]['buy_average_price'] = 0
        mocked_records.return_value[5]['sale_average_price'] = 0

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()

        assert BaseAction.objects.count() == 0
        snapshot.assert_match(ddn_import_request.error_message)

    @pytest.mark.django_db()
    def test_noActionExists_importActionsUsingDDNimporter_queryOnSecurityCoverAllPossibleSymbolsCorrectly(
        self,
        mocked_records,
        determined_security_with_market,
        ddn_import_request,
        ddn_securities,
        ddn_json_records,
        commissions,
    ):
        determined_security_with_market.symbol = 'ذرت'
        determined_security_with_market.save()

        SecurityRepository._instances = {}

        mocked_records.return_value = ddn_json_records
        mocked_records.return_value[0]['security_symbol'] = 'ذرت'
        mocked_records.return_value[0]['security_symbol_12chars'] = ''

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()

        assert BaseAction.objects.count() == 20
        assert Sale.objects.first().security == determined_security_with_market

    @pytest.mark.django_db()
    def test_noActionExists_importActionsUsingDDNimporter_queryOnSecurityCoverAllPossibleSymbolsCorrectly2(
        self, mocked_records, ddn_import_request, ddn_securities, commissions, broker
    ):
        baker.make(
            'securities.Security',
            symbol='شپنا',
            symbol_12chars='IRO1PNES0001',
            industry_code=1,
            security_type=SecurityTypeChoices.STOCK,
        )

        the_security = Security.objects.get(symbol__exact='شپنا')
        old_security_symbol = 'ذشپنا'

        mocked_records.return_value = [
            {
                'security_symbol': old_security_symbol,
                'security_symbol_12chars': '',
                'date_str': '1398/05/26',
                'buy_volume': 10000,
                'sale_volume': 0,
                'buy_average_price': 3939,
                'sale_average_price': 0,
                'broker_name': broker.name,
                'broker_csd_code': broker.csd_code,
                'csd_transaction_id': 'IRP99993891',
            }
        ]

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()

        assert BaseAction.objects.count() == 1
        assert Buy.objects.first().security == the_security

    @pytest.mark.django_db()
    def test_DDNRequestImportedBefore_tryToCreateItAgain_failed(
        self,
        mocked_records,
        ddn_import_request,
        ddn_securities,
        ddn_json_records,
        commissions,
    ):
        mocked_records.return_value = ddn_json_records

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()

        assert BaseAction.objects.count() == 20
        assert Buy.objects.count() == 10
        assert Sale.objects.count() == 10

        with pytest.raises(DuplicateImportRequestError):
            TradeImportHandler(ddn_import_request).execute()

        assert BaseAction.objects.count() == 20

    @pytest.mark.django_db()
    def test_noActionExists_tryToImportExcelWithMultipleErrors_allExceptionsReturned(
        self,
        mocked_records,
        ddn_import_request,
        ddn_securities,
        ddn_json_records,
        snapshot,
        commissions,
    ):
        mocked_records.return_value = ddn_json_records
        mocked_records.return_value[5]['buy_average_price'] = 0
        mocked_records.return_value[5]['sale_average_price'] = 0
        mocked_records.return_value[3]['date_str'] = '1399'

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()

        snapshot.assert_match(ddn_import_request.error_message)

    @pytest.mark.django_db()
    def test_securityExists_tryToLoadSecurityContainsHalfSpace_loadCorrectly(
        self,
        mocked_records,
        ddn_import_request,
        determined_security_with_market,
        commissions,
        broker,
    ):
        symbol_with_half_space = 'ض‌ه'
        corrected_symbol = 'ض ه'

        determined_security_with_market.symbol = corrected_symbol
        determined_security_with_market.save()

        mocked_records.return_value = [
            {
                'security_symbol': symbol_with_half_space,
                'security_symbol_12chars': '',
                'date_str': '1398/05/26',
                'buy_volume': 10000,
                'sale_volume': 0,
                'buy_average_price': 3939,
                'sale_average_price': 0,
                'broker_name': broker.name,
                'broker_csd_code': broker.csd_code,
                'csd_transaction_id': 'IRP1223334444',
            }
        ]

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()
        assert BaseAction.objects.count() == 1

    @pytest.mark.django_db()
    def test_securityExists_tryToLoadSecurityContainsHalfSpaceAndAlsoZal_loadCorrectly1(
        self,
        mocked_records,
        ddn_import_request,
        determined_security_with_market,
        commissions,
        broker,
    ):
        symbol_with_half_space = 'ذانرژی‌3'
        corrected_symbol = 'انرژی 3'

        determined_security_with_market.symbol = corrected_symbol
        determined_security_with_market.save()

        mocked_records.return_value = [
            {
                'security_symbol': symbol_with_half_space,
                'security_symbol_12chars': '',
                'date_str': '1398/05/26',
                'buy_volume': 10000,
                'sale_volume': 0,
                'buy_average_price': 3939,
                'sale_average_price': 0,
                'broker_name': broker.name,
                'broker_csd_code': broker.csd_code,
                'csd_transaction_id': 'IRP1223334444',
            }
        ]

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()
        assert BaseAction.objects.count() == 1

    @pytest.mark.django_db()
    def test_securityExists_tryToLoadSecurityContainsHalfSpaceAndAlsoZal_loadCorrectly2(
        self,
        mocked_records,
        ddn_import_request,
        determined_security_with_market,
        security_symbol_aliases,
        commissions,
        broker,
    ):
        symbol_with_half_space = 'ذضتن‌706'
        corrected_symbol = 'ضتوان 706'

        determined_security_with_market.symbol = corrected_symbol
        determined_security_with_market.save()

        mocked_records.return_value = [
            {
                'security_symbol': symbol_with_half_space,
                'security_symbol_12chars': '',
                'date_str': '1398/05/26',
                'buy_volume': 10000,
                'sale_volume': 0,
                'buy_average_price': 3939,
                'sale_average_price': 0,
                'broker_name': broker.name,
                'broker_csd_code': broker.csd_code,
                'csd_transaction_id': 'IRP1223334444',
            }
        ]

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()
        assert BaseAction.objects.count() == 1

    @pytest.mark.django_db()
    def test_securityExists_tryToLoadSecurityContainsSpecialCases_loadCorrectly(
        self,
        mocked_records,
        ddn_import_request,
        determined_security_with_market,
        security_symbol_aliases,
        commissions,
        broker,
    ):
        symbol_with_half_space = 'گکه‌3س‌01پ'
        corrected_symbol = 'سکه0312پ01'

        determined_security_with_market.symbol = corrected_symbol
        determined_security_with_market.save()

        mocked_records.return_value = [
            {
                'security_symbol': symbol_with_half_space,
                'security_symbol_12chars': '',
                'date_str': '1398/05/26',
                'buy_volume': 10000,
                'sale_volume': 0,
                'buy_average_price': 3939,
                'sale_average_price': 0,
                'broker_name': broker.name,
                'broker_csd_code': broker.csd_code,
                'csd_transaction_id': 'IRP1223334444',
            }
        ]

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()
        assert BaseAction.objects.count() == 1

    @pytest.mark.django_db()
    def test_noActionExists_importActionsUsingDDNimporter_buyCommissionAppliedCorrectly(
        self,
        mocked_records,
        ddn_import_request,
        determined_security_with_market,
        ddn_json_records,
        commissions,
        broker,
    ):
        mocked_records.return_value = [
            {
                'security_symbol': determined_security_with_market.symbol,
                'security_symbol_12chars': '',
                'date_str': '1398/05/26',
                'buy_volume': 10000,
                'sale_volume': 0,
                'buy_average_price': 3939,
                'sale_average_price': 0,
                'broker_name': broker.name,
                'broker_csd_code': broker.csd_code,
                'csd_transaction_id': 'IRP1223334444',
            }
        ]
        action_date = jdatetime.date(1398, 5, 26).togregorian()
        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()
        assert BaseAction.objects.count() == 1
        action = Buy.objects.first()
        assert action.security == determined_security_with_market
        commission_calculator = CommissionCalculatorWithCache()
        commission = commission_calculator.calculate_commission_amount_with_sign(
            determined_security_with_market,
            ActionTypeChoice.BUY,
            action_date,
            action.inoperative_price * action.volume,
        )
        assert action.total_value == int(
            action.inoperative_price * action.volume + commission
        )

    @pytest.mark.django_db()
    def test_noActionExists_importActionsUsingDDNimporter_saleCommissionAppliedCorrectly(
        self,
        mocked_records,
        ddn_import_request,
        determined_security_with_market,
        ddn_json_records,
        commissions,
        broker,
    ):
        mocked_records.return_value = [
            {
                'security_symbol': determined_security_with_market.symbol,
                'security_symbol_12chars': '',
                'date_str': '1398/05/26',
                'buy_volume': 0,
                'sale_volume': 10000,
                'buy_average_price': 0,
                'sale_average_price': 100,
                'broker_name': broker.name,
                'broker_csd_code': broker.csd_code,
                'csd_transaction_id': 'IRP1223334444',
            }
        ]

        action_date = jdatetime.date(1398, 5, 26).togregorian()
        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()
        assert BaseAction.objects.count() == 1
        action = Sale.objects.first()
        assert action.security == determined_security_with_market
        commission_calculator = CommissionCalculatorWithCache()
        commission = commission_calculator.calculate_commission_amount_with_sign(
            determined_security_with_market,
            ActionTypeChoice.SALE,
            action_date,
            action.inoperative_price * action.volume,
        )
        assert action.total_value == int(
            action.inoperative_price * action.volume + commission
        )

    @pytest.mark.django_db()
    def test_tradesCreatedSuccessfully_failToCreatedCorrespondingCapitalRaises_noTradeCreated(
        self,
        mocked_records,
        ddn_import_request,
        ddn_securities,
        ddn_json_records,
        capital_raise_data_from_core,
        commissions,
    ):
        ddn_import_request.apply_capital_raise = True
        ddn_import_request.save()
        mocked_records.return_value = ddn_json_records
        with pytest.raises(ImporterUnknownError):
            with mock.patch(
                'action_importers.meeting_appliers.base_meeting_applier.BaseMeetingApplier._get_meetings_from_core_api',
                side_effect=Exception,
            ):  # NOQA
                assert BaseAction.objects.count() == 0
                TradeImportHandler(ddn_import_request).execute()

        assert BaseAction.objects.count() == 0
        assert Buy.objects.count() == 0
        assert Sale.objects.count() == 0
        assert CapitalRaise.objects.count() == 0

    @pytest.mark.django_db()
    def test_ddnWithAppliDPSAndCapitalRaise_tradesFailedToCreate_noDPSAndCapitalRaiseApplied(
        self,
        mocked_records,
        ddn_import_request,
        ddn_securities,
        ddn_json_records,
        capital_raise_data_from_core,
        determined_security_with_market,
        snapshot,
        commissions,
        broker,
    ):
        ddn_import_request.apply_dps = True
        ddn_import_request.apply_capital_raise = True
        ddn_import_request.save()

        mocked_records.return_value = [
            {
                'security_symbol': 'Random',
                'security_symbol_12chars': '',
                'date_str': '1398/05/26',
                'buy_volume': 0,
                'sale_volume': 10000,
                'buy_average_price': 0,
                'sale_average_price': 100,
                'broker_name': broker.name,
                'broker_csd_code': broker.csd_code,
                'csd_transaction_id': 'IRP1223334444',
            }
        ]

        TradeImportHandler(ddn_import_request).execute()
        ddn_import_request.refresh_from_db()
        snapshot.assert_match(ddn_import_request.error_message)

    @pytest.mark.django_db()
    def test_ddnRequestIsProcessing_failedDueToApplyDPS_noActionCreatedByDDNRequest(
        self,
        mocked_records,
        ddn_securities,
        ddn_import_request,
        dps_data_from_core,
        ddn_json_records,
    ):
        mocked_records.return_value = ddn_json_records
        ddn_import_request.apply_dps = True
        ddn_import_request.save()

        with pytest.raises(ImporterUnknownError):
            with mock.patch(
                'action_importers.meeting_appliers.base_meeting_applier.BaseMeetingApplier._get_meetings_from_core_api',
                side_effect=Exception,
            ):
                assert BaseAction.objects.count() == 0
                TradeImportHandler(ddn_import_request).execute()

        assert BaseAction.objects.count() == 0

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
    def test_importWithDDN_underwriteAndCRAndDPSExistsInImport_navComponentsCreatedCorrectly(
        self,
        mocked_dps_data,
        mocked_capital_raises_data,
        mocked_capital_raise_registration_data,
        mocked_records,
        ddn_securities,
        ddn_import_request,
        dps_data_from_core,
        capital_raise_data_from_core,
        capital_raise_registration_data_from_core,
        determined_security,
        broker,
    ):
        ddn_import_request.apply_dps = True
        ddn_import_request.apply_capital_raise = True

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
                'security_symbol': determined_security.symbol,
                'security_symbol_12chars': '',
                'date_str': '1398/05/26',
                'buy_volume': 1000,
                'sale_volume': 0,
                'buy_average_price': 50,
                'sale_average_price': 0,
                'broker_name': broker.name,
                'broker_csd_code': broker.csd_code,
                'csd_transaction_id': 'IRP1223334444',
            },
        ]

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()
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
                    'portfolio': ddn_import_request.portfolio,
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
    def test_userGotDPSFromLastDDN_userImportsNewDDNFileWith_userGetsNoDPS(
        self,
        mocked_dps_data,
        mocked_capital_raises_data,
        mocked_capital_raise_registration_data,
        mocked_records,
        ddn_securities,
        ddn_import_request,
        dps_data_from_core,
        capital_raise_data_from_core,
        capital_raise_registration_data_from_core,
        broker,
    ):
        ddn_import_request.apply_dps = True
        ddn_import_request.apply_capital_raise = True

        mocked_dps_data.return_value = dps_data_from_core
        mocked_capital_raises_data.return_value = capital_raise_data_from_core
        mocked_capital_raise_registration_data.return_value = (
            capital_raise_registration_data_from_core
        )

        mocked_records.return_value = [
            {
                'security_symbol': ddn_securities[0].symbol,
                'security_symbol_12chars': '',
                'date_str': '1398/05/26',
                'buy_volume': 1000,
                'sale_volume': 0,
                'buy_average_price': 50,
                'sale_average_price': 0,
                'broker_name': broker.name,
                'broker_csd_code': broker.csd_code,
                'csd_transaction_id': 'IRP1223334444',
            },
            {
                'security_symbol': ddn_securities[0].symbol,
                'security_symbol_12chars': '',
                'date_str': '1398/06/27',
                'buy_volume': 500,
                'sale_volume': 0,
                'buy_average_price': 70,
                'sale_average_price': 0,
                'broker_name': broker.name,
                'broker_csd_code': broker.csd_code,
                'csd_transaction_id': 'IRP122333444455555',
            },
        ]

        ddn_import_request.created = datetime(2019, 11, 3, 12, 12, 12)
        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()

        assert CapitalRaise.objects.count() == 1
        assert CapitalRaiseRegistration.objects.count() == 1
        assert DPS.objects.count() == 1

        mocked_records.return_value = [
            {
                'security_symbol': ddn_securities[0].symbol,
                'security_symbol_12chars': '',
                'date_str': '1400/07/30',
                'buy_volume': 0,
                'sale_volume': 1500,
                'buy_average_price': 0,
                'sale_average_price': 150,
                'broker_name': broker.name,
                'broker_csd_code': broker.csd_code,
                'csd_transaction_id': 'IRP987654321',
            },
        ]

        ddn_import_request.uuid = 'd502ded7-7b1f-4e12-8350-542f022ce118'
        ddn_import_request.created = datetime(2024, 1, 3, 12, 12, 12)
        TradeImportHandler(ddn_import_request).execute()

        assert CapitalRaise.objects.count() == 0
        assert CapitalRaiseRegistration.objects.count() == 0
        assert DPS.objects.count() == 0

    @mock.patch(
        'action_importers.base_excel_importer._CSDSecurityResolver.get_security_by_symbol',
    )
    @pytest.mark.django_db()
    def test_noActionExists_importActionsUsingDDNForStockSecurityInBourseMarket_commissionRateBreakdownSavedCorrectly(
        self,
        mocked_security,
        mocked_records,
        ddn_import_request,
        ddn_securities,
        ddn_json_records,
        commissions,
        determined_security_with_market,
        underwrite_security,
        broker,
    ):
        object_date = date(2019, 8, 17)
        mocked_security.return_value = (
            determined_security_with_market,
            determined_security_with_market.get_trade_market(object_date),
        )
        mocked_records.return_value = [
            {
                'security_symbol': determined_security_with_market.symbol,
                'security_symbol_12chars': determined_security_with_market.symbol_12chars,
                'date_str': '1398/05/26',
                'buy_volume': 1_000,
                'sale_volume': 0,
                'buy_average_price': 10_000,
                'sale_average_price': 0,
                'broker_name': broker.name,
                'broker_csd_code': broker.csd_code,
                'csd_transaction_id': 'IRP987654321',
            }
        ]

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()
        assert Buy.objects.count() == 1

        commission_calculator = CommissionCalculatorWithCache()
        total_commission_absolute_rate = (
            commission_calculator.calculate_commission_absolute_rate(
                determined_security_with_market,
                ActionTypeChoice.BUY,
                object_date,
            )
        )
        commission_rate_breakdown = commission_calculator.get_commission_rate_breakdown(
            determined_security_with_market,
            ActionTypeChoice.BUY,
            object_date,
        )

        buy_instance = Buy.objects.first()
        total_saved_commission_rate_in_instance = 0
        for key, value in commission_rate_breakdown.items():
            assert getattr(buy_instance, key) == value
            total_saved_commission_rate_in_instance += value

        assert total_commission_absolute_rate == float(
            total_saved_commission_rate_in_instance
        )

    @mock.patch(
        'action_importers.base_excel_importer._CSDSecurityResolver.get_security_by_symbol'
    )
    @pytest.mark.django_db()
    def test_noActionExists_importActionByDDNForUnderwriteSecurityInBourseMarket_commissionRateBreakdownSavedCorrectly(
        self,
        mocked_security,
        mocked_records,
        ddn_import_request,
        ddn_securities,
        ddn_json_records,
        commissions,
        underwrite_security,
        broker,
    ):
        object_date = date(2019, 8, 17)

        underwrite_security_with_market = SecurityRepository().get_by_id(
            underwrite_security.id
        )

        mocked_security.return_value = (
            underwrite_security_with_market,
            underwrite_security_with_market.get_trade_market(object_date),
        )

        mocked_records.return_value = [
            {
                'security_symbol': underwrite_security_with_market.symbol,
                'security_symbol_12chars': underwrite_security_with_market.symbol_12chars,
                'date_str': '1398/05/26',
                'buy_volume': 1_000,
                'sale_volume': 0,
                'buy_average_price': 10_000,
                'sale_average_price': 0,
                'broker_name': broker.name,
                'broker_csd_code': broker.csd_code,
                'csd_transaction_id': 'IRP987654321',
            }
        ]

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()
        assert Buy.objects.count() == 1

        commission_calculator = CommissionCalculatorWithCache()
        total_commission_absolute_rate = (
            commission_calculator.calculate_commission_absolute_rate(
                underwrite_security_with_market,
                ActionTypeChoice.BUY,
                object_date,
            )
        )
        commission_rate_breakdown = commission_calculator.get_commission_rate_breakdown(
            underwrite_security_with_market,
            ActionTypeChoice.BUY,
            object_date,
        )

        buy_instance = Buy.objects.first()
        total_saved_commission_rate_in_instance = 0
        for key, value in commission_rate_breakdown.items():
            assert getattr(buy_instance, key) == value
            total_saved_commission_rate_in_instance += value

        assert total_commission_absolute_rate == float(
            total_saved_commission_rate_in_instance
        )

    @mock.patch(
        'action_importers.base_excel_importer._CSDSecurityResolver.get_security_by_symbol'
    )
    @pytest.mark.django_db()
    def test_noActionExists_importActionsUsingDDNForStockSecurityInBourseMarket_commissionAmountBreakdownSavedCorrectly(
        self,
        mocked_security,
        mocked_records,
        ddn_import_request,
        ddn_securities,
        ddn_json_records,
        commissions,
        determined_security_with_market,
        underwrite_security,
        broker,
    ):
        object_date = date(2019, 8, 17)
        mocked_security.return_value = (
            determined_security_with_market,
            determined_security_with_market.get_trade_market(object_date),
        )
        mocked_records.return_value = [
            {
                'security_symbol': determined_security_with_market.symbol,
                'security_symbol_12chars': determined_security_with_market.symbol_12chars,
                'date_str': '1398/05/26',
                'buy_volume': 1_000,
                'sale_volume': 0,
                'buy_average_price': 1_000,
                'sale_average_price': 0,
                'broker_name': broker.name,
                'broker_csd_code': broker.csd_code,
                'csd_transaction_id': 'IRP987654321',
            }
        ]

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()
        assert Buy.objects.count() == 1

        commission_calculator = CommissionCalculatorWithCache()
        total_commission_amount = (
            commission_calculator.calculate_commission_amount_with_sign(
                determined_security_with_market,
                ActionTypeChoice.BUY,
                object_date,
                trade_value=1_000 * 1_000,
            )
        )
        commission_amount_breakdown = (
            commission_calculator.get_commission_amount_breakdown_with_sign(
                determined_security_with_market,
                ActionTypeChoice.BUY,
                object_date,
                total_traded_value=1_000 * 1_000,
            )
        )

        buy_instance = Buy.objects.first()

        total_saved_commission_amount_in_instance = 0
        for key, value in commission_amount_breakdown.items():
            assert getattr(buy_instance, key) == value
            total_saved_commission_amount_in_instance += value

        assert total_commission_amount == float(
            total_saved_commission_amount_in_instance
        )

        assert (
            buy_instance.total_value
            == 1003712
            == 1_000_000 + total_saved_commission_amount_in_instance
        )

    @pytest.mark.django_db()
    def test_noActionExists_importActionsUsingDDNimporterWithBrokerCSDCodes_brokersAssignedCorrectlyBasedOnBrokerCode(
        self,
        mocked_records,
        ddn_import_request,
        ddn_securities,
        ddn_json_records,
        commissions,
        brokers,
    ):
        mocked_records.return_value = [
            {
                'security_symbol': ddn_securities[0].symbol,
                'security_symbol_12chars': ddn_securities[0].symbol_12chars,
                'date_str': '1398/05/26',
                'buy_volume': 500,
                'sale_volume': 0,
                'buy_average_price': 50,
                'sale_average_price': 0,
                'broker_name': '',
                'broker_csd_code': brokers[0].csd_code,
                'csd_transaction_id': 'IRP987654321',
            },
            {
                'security_symbol': ddn_securities[0].symbol,
                'security_symbol_12chars': ddn_securities[0].symbol_12chars,
                'date_str': '1398/05/26',
                'buy_volume': 0,
                'sale_volume': 200,
                'buy_average_price': 0,
                'sale_average_price': 10,
                'broker_name': '',
                'broker_csd_code': brokers[1].csd_code,
                'csd_transaction_id': 'IRP123456789',
            },
        ]

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()

        assert BaseAction.objects.count() == 2
        assert Buy.objects.count() == 1
        assert Sale.objects.count() == 1

        assert Buy.objects.first().broker == brokers[0]
        assert Sale.objects.first().broker == brokers[1]

    @pytest.mark.django_db()
    def test_brokerNameContainsHalfSpace_importActionsUsingDDNImporter_existingBrokerAssigned(
        self,
        mocked_records,
        ddn_import_request,
        ddn_securities,
        commissions,
        brokers,
    ):
        mocked_records.return_value = [
            {
                'security_symbol': ddn_securities[0].symbol,
                'security_symbol_12chars': ddn_securities[0].symbol_12chars,
                'date_str': '1398/05/26',
                'buy_volume': 500,
                'sale_volume': 0,
                'buy_average_price': 50,
                'sale_average_price': 0,
                'broker_name': brokers[0].name.replace(' ', '\u200c'),
                'broker_csd_code': '',
                'csd_transaction_id': 'IRP987654321',
            },
        ]

        TradeImportHandler(ddn_import_request).execute()

        assert Buy.objects.count() == 1
        assert Buy.objects.first().broker == brokers[0]

    @pytest.mark.django_db()
    def test_brokerCSDCodeDoesNotExist_importActionsUsingDDNImporter_newBrokerCreatedWithProposedName(
        self,
        mocked_records,
        ddn_import_request,
        ddn_securities,
        ddn_json_records,
        commissions,
    ):
        assert (
            Broker.objects.count() == 1
        )  # The Default Broker Is Created In The Data-Migration

        mocked_records.return_value = [
            {
                'security_symbol': ddn_securities[0].symbol,
                'security_symbol_12chars': ddn_securities[0].symbol_12chars,
                'date_str': '1398/05/26',
                'buy_volume': 500,
                'sale_volume': 0,
                'buy_average_price': 50,
                'sale_average_price': 0,
                'broker_name': 'RANDOM-WEIRD-BROKER-NAME1',
                'broker_csd_code': 'RANDOM-WEIRD-BROKER-CODE1',
                'csd_transaction_id': 'IRP123456789',
            },
            {
                'security_symbol': ddn_securities[0].symbol,
                'security_symbol_12chars': ddn_securities[0].symbol_12chars,
                'date_str': '1398/05/26',
                'buy_volume': 0,
                'sale_volume': 200,
                'buy_average_price': 0,
                'sale_average_price': 10,
                'broker_name': 'RANDOM-WEIRD-BROKER-NAME2',
                'broker_csd_code': 'RANDOM-WEIRD-BROKER-CODE2',
                'csd_transaction_id': 'IRP987654321',
            },
        ]

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()

        assert BaseAction.objects.count() == 2
        assert Buy.objects.count() == 1
        assert Sale.objects.count() == 1

        assert Broker.objects.count() == 3
        assert Sale.objects.first().broker.csd_code == 'RANDOM-WEIRD-BROKER-CODE2'
        assert Sale.objects.first().broker.name is None
        assert Sale.objects.first().broker.proposed_name == 'RANDOM-WEIRD-BROKER-NAME2'
        assert Buy.objects.first().broker.csd_code == 'RANDOM-WEIRD-BROKER-CODE1'
        assert Buy.objects.first().broker.name is None
        assert Buy.objects.first().broker.proposed_name == 'RANDOM-WEIRD-BROKER-NAME1'

    @pytest.mark.django_db()
    def test_importActionsUsingDDNimporter_brokerCSDCodeAndNameAreEmpty_defaultBrokerOfPortfolioIsUsed(
        self,
        mocked_records,
        ddn_import_request,
        ddn_securities,
        ddn_json_records,
        snapshot,
        commissions,
    ):
        assert (
            Broker.objects.count() == 1
        )  # The Default Broker Is Created In The Data-Migration

        mocked_records.return_value = [
            {
                'security_symbol': ddn_securities[0].symbol,
                'security_symbol_12chars': ddn_securities[0].symbol_12chars,
                'date_str': '1398/05/26',
                'buy_volume': 500,
                'sale_volume': 0,
                'buy_average_price': 50,
                'sale_average_price': 0,
                'broker_name': '',
                'broker_csd_code': '',
                'csd_transaction_id': 'IRP123456789',
            },
            {
                'security_symbol': ddn_securities[0].symbol,
                'security_symbol_12chars': ddn_securities[0].symbol_12chars,
                'date_str': '1398/05/26',
                'buy_volume': 0,
                'sale_volume': 200,
                'buy_average_price': 0,
                'sale_average_price': 10,
                'broker_name': '',
                'broker_csd_code': '',
                'csd_transaction_id': 'IRP009009009',
            },
        ]

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()

        assert BaseAction.objects.count() == 2
        assert Buy.objects.count() == 1
        assert Sale.objects.count() == 1

        default_broker_of_portfolio = get_portfolio_preferences(
            portfolio=ddn_import_request.portfolio, date=date(2019, 8, 17)
        ).default_broker

        assert Sale.objects.first().broker == default_broker_of_portfolio
        assert Buy.objects.first().broker == default_broker_of_portfolio

    @pytest.mark.django_db()
    def test_actionsWithCSDTransactionIDExists_actionsImportedWithSameCSDTransactionID_DuplicatedIDsAreNotImpoted(
        self,
        mocked_records,
        ddn_import_request,
        ddn_securities,
        ddn_json_records,
        commissions,
        brokers,
        buy,
        sale,
        snapshot,
        broker,
    ):
        buy.csd_transaction_id = 'IRP987654321'
        buy.save()

        sale.csd_transaction_id = 'IRP123'
        sale.save()

        mocked_records.return_value = ddn_json_records
        mocked_records.return_value.append(
            {
                'security_symbol': ddn_securities[0].symbol,
                'security_symbol_12chars': ddn_securities[0].symbol_12chars,
                'date_str': '1398/05/26',
                'buy_volume': 500,
                'sale_volume': 0,
                'buy_average_price': 50,
                'sale_average_price': 0,
                'broker_name': '',
                'broker_csd_code': '',
                'csd_transaction_id': 'IRP987654321',
            },
        )
        mocked_records.return_value.append(
            {
                'security_symbol': ddn_securities[0].symbol,
                'security_symbol_12chars': ddn_securities[0].symbol_12chars,
                'date_str': '1398/05/26',
                'buy_volume': 0,
                'sale_volume': 200,
                'buy_average_price': 0,
                'sale_average_price': 10,
                'broker_name': '',
                'broker_csd_code': '',
                'csd_transaction_id': 'IRP123',
            },
        )

        assert BaseAction.objects.count() == 2
        TradeImportHandler(ddn_import_request).execute()

        assert (
            BaseAction.objects.filter(tracing_number=ddn_import_request.uuid).count()
            != 22
        )
        assert (
            BaseAction.objects.filter(tracing_number=ddn_import_request.uuid).count()
            == 20
        )
        ddn_import_request.refresh_from_db()
        snapshot.assert_match(ddn_import_request.warning_message)
        assert ddn_import_request.status == ImportStatusChoices.SUCCESS

    @mock.patch(
        'commissions.commission_calculator.CommissionCalculatorWithCache._get_trade_commission_object'
    )
    @pytest.mark.django_db()
    def test_cashbackRecordExists_actionImporterIsCalled_cashbacksAreAppliedInBuyCorrectly(
        self,
        mocked_trade_commission_object,
        mocked_records,
        ddn_import_request,
        ddn_json_records,
        determined_security_with_market,
    ):
        brokers_commission_rate = 0.1

        trade_commission_instance = TradeCommission.objects.create(
            trade_type=TradeTypeChoices.BUY,
            trade_market=MarketChoice.BOURSE,
            start_date=datetime(1900, 1, 1).date(),
            asset_type=SecurityTypeChoices.STOCK,
            brokers_rate=str(brokers_commission_rate),
            brokers_cap=300_000_000,
            bourse_retail_trades_rate='0.00',
            bourse_retail_trades_cap=0,
            central_depository_rate='0.00',
            central_depository_cap=0,
            IT_management_rate='0.00',
            IT_management_cap=0,
            bourse_supervision_rate='0.00',
            bourse_supervision_cap=0,
            rayan_rate=0,
            rayan_cap=0,
            tax_rate=0,
        )

        mocked_trade_commission_object.return_value = trade_commission_instance

        Cashback.objects.create(
            start_date=date(1900, 8, 17),
            end_date=date(2100, 8, 17),
            portfolio=ddn_import_request.portfolio,
            cashback_rate=0.5,
            broker=get_default_broker(),
        )

        mocked_records.return_value = [
            {
                'security_symbol': determined_security_with_market.symbol,
                'security_symbol_12chars': '',
                'date_str': '1398/05/26',
                'buy_volume': 500,
                'sale_volume': 0,
                'buy_average_price': 20,
                'sale_average_price': 0,
                'broker_name': '',
                'broker_csd_code': '',
                'csd_transaction_id': 'IRP987654321',
            },
        ]

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()
        assert Buy.objects.count() == 1

        buy_instance = Buy.objects.first()
        assert buy_instance.broker == get_default_broker()
        assert buy_instance.total_value == 10000 * (
            1 + brokers_commission_rate
        ) - 10000 * (brokers_commission_rate * 0.5)
        assert buy_instance.cashback_amount == 10000 * (brokers_commission_rate * 0.5)

    @mock.patch(
        'commissions.commission_calculator.CommissionCalculatorWithCache._get_trade_commission_object'
    )
    @pytest.mark.django_db()
    def test_cashbackRecordExists_actionImporterIsCalled_cashbacksAreAppliedInSaleCorrectly(
        self,
        mocked_trade_commission_object,
        mocked_records,
        ddn_import_request,
        ddn_json_records,
        determined_security_with_market,
    ):
        brokers_commission_rate = 0.1
        TradeCommission.objects.all().delete()

        trade_commission_instance = TradeCommission.objects.create(
            trade_type=TradeTypeChoices.SALE,
            trade_market=MarketChoice.BOURSE,
            start_date=datetime(1900, 1, 1).date(),
            asset_type=SecurityTypeChoices.STOCK,
            brokers_rate=str(brokers_commission_rate),
            brokers_cap=300_000_000,
            bourse_retail_trades_rate='0.00',
            bourse_retail_trades_cap=0,
            central_depository_rate='0.00',
            central_depository_cap=0,
            IT_management_rate='0.00',
            IT_management_cap=0,
            bourse_supervision_rate='0.00',
            bourse_supervision_cap=0,
            rayan_rate=0,
            rayan_cap=0,
            tax_rate=0,
        )

        mocked_trade_commission_object.return_value = trade_commission_instance

        Cashback.objects.create(
            start_date=date(1900, 8, 17),
            end_date=date(2100, 8, 17),
            portfolio=ddn_import_request.portfolio,
            cashback_rate=0.5,
            broker=get_default_broker(),
        )

        mocked_records.return_value = [
            {
                'security_symbol': determined_security_with_market.symbol,
                'security_symbol_12chars': '',
                'date_str': '1398/05/26',
                'buy_volume': 0,
                'sale_volume': 200,
                'buy_average_price': 0,
                'sale_average_price': 50,
                'broker_name': '',
                'broker_csd_code': '',
                'csd_transaction_id': 'IRP987654321',
            },
        ]

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()
        assert Sale.objects.count() == 1

        sale_instance = Sale.objects.first()
        assert sale_instance.broker == get_default_broker()
        assert sale_instance.cashback_amount == 10000 * (brokers_commission_rate * 0.5)
        assert sale_instance.total_value == 10000 * (
            1 - brokers_commission_rate
        ) + 10000 * (brokers_commission_rate * 0.5)

    @mock.patch(
        'commissions.commission_calculator.CommissionCalculatorWithCache._get_trade_commission_object'
    )
    @pytest.mark.django_db()
    def test_cashbackRecordExist_buyImportedWithBrokerCommissionCap_cashbacksCalculatedBasedOnTheCommissionCap(
        self,
        mocked_trade_commission_object,
        mocked_records,
        ddn_import_request,
        ddn_json_records,
        determined_security_with_market,
    ):
        brokers_commission_rate = 0.1
        brokers_commission_cap = 1_000

        trade_commission_instance = TradeCommission.objects.create(
            trade_type=TradeTypeChoices.BUY,
            trade_market=MarketChoice.BOURSE,
            start_date=datetime(1900, 1, 1).date(),
            asset_type=SecurityTypeChoices.STOCK,
            brokers_rate=str(brokers_commission_rate),
            brokers_cap=brokers_commission_cap,
            bourse_retail_trades_rate='0.00',
            bourse_retail_trades_cap=0,
            central_depository_rate='0.00',
            central_depository_cap=0,
            IT_management_rate='0.00',
            IT_management_cap=0,
            bourse_supervision_rate='0.00',
            bourse_supervision_cap=0,
            rayan_rate=0,
            rayan_cap=0,
            tax_rate=0,
        )

        mocked_trade_commission_object.return_value = trade_commission_instance

        Cashback.objects.create(
            start_date=date(1900, 8, 17),
            end_date=date(2100, 8, 17),
            portfolio=ddn_import_request.portfolio,
            cashback_rate=0.5,
            broker=get_default_broker(),
        )

        mocked_records.return_value = [
            {
                'security_symbol': determined_security_with_market.symbol,
                'security_symbol_12chars': '',
                'date_str': '1398/05/26',
                'buy_volume': 5000,
                'sale_volume': 0,
                'buy_average_price': 200,
                'sale_average_price': 0,
                'broker_name': '',
                'broker_csd_code': '',
                'csd_transaction_id': 'IRP987654321',
            },
        ]

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()
        assert Buy.objects.count() == 1

        buy_instance = Buy.objects.first()
        assert buy_instance.broker == get_default_broker()
        assert buy_instance.total_value == 1_000_000 + brokers_commission_cap - (
            brokers_commission_cap * 0.5
        )
        assert buy_instance.cashback_amount == (brokers_commission_cap * 0.5)

    @mock.patch(
        'commissions.commission_calculator.CommissionCalculatorWithCache._get_trade_commission_object'
    )
    @pytest.mark.django_db()
    def test_cashbackRecordExist_saleImportedWithBrokerCommissionCap_cashbacksCalculatedBasedOnTheCommissionCap(
        self,
        mocked_trade_commission_object,
        mocked_records,
        ddn_import_request,
        ddn_json_records,
        determined_security_with_market,
    ):
        brokers_commission_rate = 0.1
        brokers_commission_cap = 1_000

        trade_commission_instance = TradeCommission.objects.create(
            trade_type=TradeTypeChoices.SALE,
            trade_market=MarketChoice.BOURSE,
            start_date=datetime(1900, 1, 1).date(),
            asset_type=SecurityTypeChoices.STOCK,
            brokers_rate=str(brokers_commission_rate),
            brokers_cap=brokers_commission_cap,
            bourse_retail_trades_rate='0.00',
            bourse_retail_trades_cap=0,
            central_depository_rate='0.00',
            central_depository_cap=0,
            IT_management_rate='0.00',
            IT_management_cap=0,
            bourse_supervision_rate='0.00',
            bourse_supervision_cap=0,
            rayan_rate=0,
            rayan_cap=0,
            tax_rate=0,
        )

        mocked_trade_commission_object.return_value = trade_commission_instance

        Cashback.objects.create(
            start_date=date(1900, 8, 17),
            end_date=date(2100, 8, 17),
            portfolio=ddn_import_request.portfolio,
            cashback_rate=0.5,
            broker=get_default_broker(),
        )

        mocked_records.return_value = [
            {
                'security_symbol': determined_security_with_market.symbol,
                'security_symbol_12chars': '',
                'date_str': '1398/05/26',
                'buy_volume': 0,
                'sale_volume': 5000,
                'buy_average_price': 0,
                'sale_average_price': 200,
                'broker_name': '',
                'broker_csd_code': '',
                'csd_transaction_id': 'IRP987654321',
            },
        ]

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()
        assert Sale.objects.count() == 1

        sale_instance = Sale.objects.first()
        assert sale_instance.broker == get_default_broker()
        assert sale_instance.cashback_amount == (brokers_commission_cap * 0.5)
        assert sale_instance.total_value == (1_000_000 - brokers_commission_cap) + (
            brokers_commission_cap * 0.5
        )

    @pytest.mark.django_db()
    @mock.patch('securities.price_v2.Price.get_price_of_security_for_a_date')
    def test_ddnRowWithCPrefix_physicalLongCallSettlementRow_optionSettlementCreatedCorrectly(
        self,
        mocked_price_of_underlying_asset,
        mocked_records,
        ddn_import_request,
        call_security_1100,
        broker,
    ):
        mocked_price_of_underlying_asset.return_value = 293
        mocked_records.return_value = [
            {
                'security_symbol': 'C' + call_security_1100.symbol[1:],
                'security_symbol_12chars': '',
                'date_str': '1404/01/27',
                'buy_volume': 10000,
                'sale_volume': 0,
                'buy_average_price': 24000,
                'sale_average_price': 0,
                'broker_name': broker.name,
                'broker_csd_code': broker.csd_code,
                'csd_transaction_id': 'IRPT1560835975',
            }
        ]

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()

        assert OptionSettlement.objects.count() == 1
        assert Buy.objects.count() == 0
        assert Sale.objects.count() == 0

        settlement = OptionSettlement.objects.first()
        assert settlement.option_type == OptionTypeChoices.CALL
        assert settlement.security == call_security_1100
        assert (
            settlement.underlying_asset
            == call_security_1100.option_detail.underlying_asset
        )
        assert settlement.strike_price == 24000
        assert (
            settlement.contract_size == call_security_1100.option_detail.contract_size
        )
        assert settlement.underlying_asset_price == 293
        assert settlement.physical_settlement_volume == 10
        assert (
            settlement.settlement_commission_amount
            == 10000
            * 24000
            * _OptionSettlementDataExtractor.SETTLEMENT_COMMISSION_RATE
            * -1
        )
        assert (
            settlement.settlement_commission_rate
            == _OptionSettlementDataExtractor.SETTLEMENT_COMMISSION_RATE
        )
        assert settlement.cash_settlement_volume == 0
        assert settlement.dismissed_volume == 0
        assert settlement.defaulted_volume == 0
        assert settlement.csd_transaction_id == 'IRPT1560835975'

    @pytest.mark.django_db()
    @mock.patch('securities.price_v2.Price.get_price_of_security_for_a_date')
    def test_ddnRowWithCPrefix_physicalShortCallSettlementRow_optionSettlementCreatedCorrectly(
        self,
        mocked_price_of_underlying_asset,
        mocked_records,
        ddn_import_request,
        call_security_1100,
        broker,
    ):
        mocked_price_of_underlying_asset.return_value = 293
        mocked_records.return_value = [
            {
                'security_symbol': 'C' + call_security_1100.symbol[1:],
                'security_symbol_12chars': '',
                'date_str': '1404/01/27',
                'buy_volume': 0,
                'sale_volume': 10000,
                'buy_average_price': 0,
                'sale_average_price': 24000,
                'broker_name': broker.name,
                'broker_csd_code': broker.csd_code,
                'csd_transaction_id': 'IRPT1560835975',
            }
        ]

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()

        assert OptionSettlement.objects.count() == 1
        assert Buy.objects.count() == 0
        assert Sale.objects.count() == 0

        settlement = OptionSettlement.objects.first()
        assert settlement.option_type == OptionTypeChoices.CALL
        assert settlement.security == call_security_1100
        assert (
            settlement.underlying_asset
            == call_security_1100.option_detail.underlying_asset
        )
        assert settlement.strike_price == 24000
        assert (
            settlement.contract_size == call_security_1100.option_detail.contract_size
        )
        assert settlement.underlying_asset_price == 293
        assert settlement.physical_settlement_volume == -10
        assert (
            settlement.settlement_commission_amount
            == 10000
            * 24000
            * _OptionSettlementDataExtractor.SETTLEMENT_COMMISSION_RATE
            * -1
        )
        assert (
            settlement.settlement_commission_rate
            == _OptionSettlementDataExtractor.SETTLEMENT_COMMISSION_RATE
        )
        assert settlement.cash_settlement_volume == 0
        assert settlement.dismissed_volume == 0
        assert settlement.defaulted_volume == 0
        assert settlement.csd_transaction_id == 'IRPT1560835975'

    @pytest.mark.django_db()
    @mock.patch('securities.price_v2.Price.get_price_of_security_for_a_date')
    def test_ddnRowWithPPrefix_physicalShortPutSettlementRow_optionSettlementCreatedCorrectly(
        self,
        mocked_underlying_asset_price,
        mocked_records,
        ddn_import_request,
        put_security_900,
        broker,
    ):
        mocked_underlying_asset_price.return_value = 295
        mocked_records.return_value = [
            {
                'security_symbol': 'P' + put_security_900.symbol[1:],
                'security_symbol_12chars': '',
                'date_str': '1404/03/07',
                'buy_volume': 5000,
                'sale_volume': 0,
                'buy_average_price': 588,
                'sale_average_price': 0,
                'broker_name': broker.name,
                'broker_csd_code': broker.csd_code,
                'csd_transaction_id': 'IRPT1928349776',
            }
        ]

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()

        assert OptionSettlement.objects.count() == 1
        assert Buy.objects.count() == 0

        settlement = OptionSettlement.objects.first()
        assert settlement.option_type == OptionTypeChoices.PUT
        assert settlement.security == put_security_900
        assert settlement.strike_price == 588
        assert settlement.underlying_asset_price == 295
        assert settlement.physical_settlement_volume == -5
        assert settlement.cash_settlement_volume == 0
        assert settlement.dismissed_volume == 0
        assert settlement.defaulted_volume == 0

    @pytest.mark.django_db()
    @mock.patch('securities.price_v2.Price.get_price_of_security_for_a_date')
    def test_ddnRowWithPPrefix_physicalLongPutSettlementRow_optionSettlementCreatedCorrectly(
        self,
        mocked_underlying_asset_price,
        mocked_records,
        ddn_import_request,
        put_security_900,
        broker,
    ):
        mocked_underlying_asset_price.return_value = 295
        mocked_records.return_value = [
            {
                'security_symbol': 'P' + put_security_900.symbol[1:],
                'security_symbol_12chars': '',
                'date_str': '1404/03/07',
                'buy_volume': 0,
                'sale_volume': 5000,
                'buy_average_price': 0,
                'sale_average_price': 588,
                'broker_name': broker.name,
                'broker_csd_code': broker.csd_code,
                'csd_transaction_id': 'IRPT1928349776',
            }
        ]

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()

        assert OptionSettlement.objects.count() == 1
        assert Buy.objects.count() == 0

        settlement = OptionSettlement.objects.first()
        assert settlement.option_type == OptionTypeChoices.PUT
        assert settlement.security == put_security_900
        assert settlement.strike_price == 588
        assert settlement.underlying_asset_price == 295
        assert settlement.physical_settlement_volume == 5
        assert settlement.cash_settlement_volume == 0
        assert settlement.dismissed_volume == 0
        assert settlement.defaulted_volume == 0

    @pytest.mark.django_db()
    @mock.patch('securities.price_v2.Price.get_price_of_security_for_a_date')
    def test_ddnRowWithRPrefix_physicalInsurerPutSettlementRow_optionSettlementCreatedCorrectly(
        self,
        mocked_underlying_asset_price,
        mocked_records,
        ddn_import_request,
        insurer_security_900,
        broker,
    ):
        mocked_underlying_asset_price.return_value = 909
        mocked_records.return_value = [
            {
                'security_symbol': 'R' + insurer_security_900.symbol[1:],
                'security_symbol_12chars': '',
                'date_str': '1404/03/07',
                'buy_volume': 0,
                'sale_volume': 5000,
                'buy_average_price': 0,
                'sale_average_price': 588,
                'broker_name': broker.name,
                'broker_csd_code': broker.csd_code,
                'csd_transaction_id': 'IRPT1928349777',
            }
        ]

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()

        assert OptionSettlement.objects.count() == 1
        assert Buy.objects.count() == 0

        settlement = OptionSettlement.objects.first()
        assert settlement.option_type == OptionTypeChoices.PUT
        assert settlement.security == insurer_security_900
        assert settlement.underlying_asset_price == 909
        assert settlement.strike_price == 588
        assert settlement.physical_settlement_volume == 5
        assert settlement.cash_settlement_volume == 0
        assert settlement.dismissed_volume == 0
        assert settlement.defaulted_volume == 0
        assert (
            settlement.settlement_commission_amount
            == 5000
            * 588
            * _OptionSettlementDataExtractor.SETTLEMENT_COMMISSION_RATE
            * -1
        )
        assert (
            settlement.settlement_commission_rate
            == _OptionSettlementDataExtractor.SETTLEMENT_COMMISSION_RATE
        )
        assert settlement.defaulted_penalty_amount == 0
        assert (
            settlement.defaulted_penalty_rate
            == _OptionSettlementDataExtractor.DEFAULT_PENALTY_RATE
        )

    @pytest.mark.django_db()
    @mock.patch('securities.price_v2.Price.get_price_of_security_for_a_date')
    def test_ddnRowWithDPrefix_defaultedLongCallRow_optionSettlementCreatedCorrectly(
        self,
        mocked_underlying_asset_price,
        mocked_records,
        ddn_import_request,
        call_security_1100,
        broker,
    ):
        mocked_underlying_asset_price.return_value = 900
        mocked_records.return_value = [
            {
                'security_symbol': 'D' + call_security_1100.symbol[1:],
                'security_symbol_12chars': '',
                'date_str': '1404/01/27',
                'buy_volume': 0,
                'sale_volume': 13000,
                'buy_average_price': 0,
                'sale_average_price': 24000,
                'broker_name': broker.name,
                'broker_csd_code': broker.csd_code,
                'csd_transaction_id': 'IRPT1560837219',
            }
        ]

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()
        assert OptionSettlement.objects.count() == 1
        assert Buy.objects.count() == 0
        assert Sale.objects.count() == 0

        settlement = OptionSettlement.objects.first()
        assert settlement.option_type == OptionTypeChoices.CALL
        assert settlement.security == call_security_1100
        assert settlement.underlying_asset_price == 900
        assert settlement.strike_price == 24000
        assert settlement.physical_settlement_volume == 0
        assert settlement.cash_settlement_volume == 0
        assert settlement.dismissed_volume == 0
        assert settlement.defaulted_volume == 13
        assert settlement.settlement_commission_amount == 0
        assert (
            settlement.settlement_commission_rate
            == _OptionSettlementDataExtractor.SETTLEMENT_COMMISSION_RATE
        )
        assert (
            settlement.defaulted_penalty_amount
            == _OptionSettlementDataExtractor.DEFAULT_PENALTY_RATE * 13 * 24000 * 1000
        )
        assert (
            settlement.defaulted_penalty_rate
            == _OptionSettlementDataExtractor.DEFAULT_PENALTY_RATE
        )

    @pytest.mark.django_db()
    @mock.patch('securities.price_v2.Price.get_price_of_security_for_a_date')
    def test_ddnRowWithDPrefix_defaultedShortCallRow_optionSettlementCreatedCorrectly(
        self,
        mocked_underlying_asset_price,
        mocked_records,
        ddn_import_request,
        call_security_1100,
        broker,
    ):
        mocked_underlying_asset_price.return_value = 900
        mocked_records.return_value = [
            {
                'security_symbol': 'D' + call_security_1100.symbol[1:],
                'security_symbol_12chars': '',
                'date_str': '1404/01/27',
                'buy_volume': 13000,
                'sale_volume': 0,
                'buy_average_price': 24000,
                'sale_average_price': 0,
                'broker_name': broker.name,
                'broker_csd_code': broker.csd_code,
                'csd_transaction_id': 'IRPT1560837219',
            }
        ]

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()
        assert OptionSettlement.objects.count() == 1
        assert Buy.objects.count() == 0
        assert Sale.objects.count() == 0

        settlement = OptionSettlement.objects.first()
        assert settlement.option_type == OptionTypeChoices.CALL
        assert settlement.security == call_security_1100
        assert settlement.underlying_asset_price == 900
        assert settlement.strike_price == 24000
        assert settlement.physical_settlement_volume == 0
        assert settlement.cash_settlement_volume == 0
        assert settlement.dismissed_volume == 0
        assert settlement.defaulted_volume == -13
        assert settlement.settlement_commission_amount == 0
        assert (
            settlement.settlement_commission_rate
            == _OptionSettlementDataExtractor.SETTLEMENT_COMMISSION_RATE
        )
        assert (
            settlement.defaulted_penalty_amount
            == _OptionSettlementDataExtractor.DEFAULT_PENALTY_RATE
            * 13
            * 24000
            * 1000
            * -1
        )
        assert (
            settlement.defaulted_penalty_rate
            == _OptionSettlementDataExtractor.DEFAULT_PENALTY_RATE
        )

    @pytest.mark.django_db()
    @mock.patch('securities.price_v2.Price.get_price_of_security_for_a_date')
    def test_ddnMixedRows_tradesAndOptionSettlements_allCreatedCorrectly(
        self,
        mocked_underlying_asset_price,
        mocked_records,
        ddn_import_request,
        ddn_securities,
        call_security_1100,
        commissions,
        broker,
    ):
        mocked_underlying_asset_price.return_value = 888
        mocked_records.return_value = [
            {
                'security_symbol': ddn_securities[0].symbol,
                'security_symbol_12chars': ddn_securities[0].symbol_12chars,
                'date_str': '1398/05/26',
                'buy_volume': 500,
                'sale_volume': 0,
                'buy_average_price': 50,
                'sale_average_price': 0,
                'broker_name': broker.name,
                'broker_csd_code': broker.csd_code,
                'csd_transaction_id': 'IRP111',
            },
            {
                'security_symbol': ddn_securities[0].symbol,
                'security_symbol_12chars': ddn_securities[0].symbol_12chars,
                'date_str': '1398/05/26',
                'buy_volume': 0,
                'sale_volume': 200,
                'buy_average_price': 0,
                'sale_average_price': 40,
                'broker_name': broker.name,
                'broker_csd_code': broker.csd_code,
                'csd_transaction_id': 'IRP222',
            },
            {
                'security_symbol': 'C' + call_security_1100.symbol[1:],
                'security_symbol_12chars': '',
                'date_str': '1404/01/27',
                'buy_volume': 10000,
                'sale_volume': 0,
                'buy_average_price': 24000,
                'sale_average_price': 0,
                'broker_name': broker.name,
                'broker_csd_code': broker.csd_code,
                'csd_transaction_id': 'IRPT333',
            },
            {
                'security_symbol': 'D' + call_security_1100.symbol[1:],
                'security_symbol_12chars': '',
                'date_str': '1404/01/27',
                'buy_volume': 0,
                'sale_volume': 4000,
                'buy_average_price': 0,
                'sale_average_price': 24000,
                'broker_name': broker.name,
                'broker_csd_code': broker.csd_code,
                'csd_transaction_id': 'IRPT444',
            },
        ]

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()

        assert BaseAction.objects.count() == 4
        assert Buy.objects.count() == 1
        assert Sale.objects.count() == 1
        assert OptionSettlement.objects.count() == 2

    @pytest.mark.django_db()
    @mock.patch('securities.price_v2.Price.get_price_of_security_for_a_date')
    def test_optionSettlementExists_importRowWithSameCSDTransactionID_duplicateSkippedWithWarning(
        self,
        mocked_underlying_asset_price,
        mocked_records,
        ddn_import_request,
        call_security_1100,
        broker,
        ddn_securities,
        commissions,
    ):
        mocked_underlying_asset_price.return_value = 780
        OptionSettlement.objects.create_with_explicit_actor(
            actor='manual',
            security=call_security_1100,
            portfolio=ddn_import_request.portfolio,
            underlying_asset=call_security_1100.option_detail.underlying_asset,
            strike_price=call_security_1100.option_detail.strike_price,
            contract_size=call_security_1100.option_detail.contract_size,
            underlying_asset_price=24000,
            physical_settlement_volume=5000,
            cash_settlement_volume=0,
            dismissed_volume=0,
            option_type=OptionTypeChoices.CALL,
            datetime=datetime(2025, 4, 16, 12, 0, 0),
            csd_transaction_id='IRPT1560835975',
        )

        mocked_records.return_value = [
            {
                'security_symbol': 'C' + call_security_1100.symbol[1:],
                'security_symbol_12chars': '',
                'date_str': '1404/01/27',
                'buy_volume': 10000,
                'sale_volume': 0,
                'buy_average_price': 24000,
                'sale_average_price': 0,
                'broker_name': broker.name,
                'broker_csd_code': broker.csd_code,
                'csd_transaction_id': 'IRPT1560835975',
            },
            {
                'security_symbol': ddn_securities[0].symbol,
                'security_symbol_12chars': ddn_securities[0].symbol_12chars,
                'date_str': '1398/05/26',
                'buy_volume': 0,
                'sale_volume': 200,
                'buy_average_price': 0,
                'sale_average_price': 40,
                'broker_name': broker.name,
                'broker_csd_code': broker.csd_code,
                'csd_transaction_id': 'IRP222',
            },
        ]

        assert OptionSettlement.objects.count() == 1
        TradeImportHandler(ddn_import_request).execute()

        assert OptionSettlement.objects.count() == 1
        ddn_import_request.refresh_from_db()
        assert ddn_import_request.status == ImportStatusChoices.SUCCESS
        assert 'IRPT1560835975' in ddn_import_request.warning_message

    @mock.patch(
        'commissions.commission_calculator.CommissionCalculatorWithCache._get_trade_commission_object'
    )
    @pytest.mark.django_db()
    def test_cashbackRepositoryCreated_runDDNExcelImporter_cashbackRepositoryIsInvalidated(
        self,
        mocked_trade_commission_object,
        mocked_records,
        ddn_import_request,
        ddn_json_records,
        determined_security_with_market,
    ):

        brokers_commission_rate = 0.1
        trade_commission_instance = TradeCommission.objects.create(
            trade_type=TradeTypeChoices.BUY,
            trade_market=MarketChoice.BOURSE,
            start_date=datetime(1900, 1, 1).date(),
            asset_type=SecurityTypeChoices.STOCK,
            brokers_rate=str(brokers_commission_rate),
            brokers_cap=300_000_000,
            bourse_retail_trades_rate='0.00',
            bourse_retail_trades_cap=0,
            central_depository_rate='0.00',
            central_depository_cap=0,
            IT_management_rate='0.00',
            IT_management_cap=0,
            bourse_supervision_rate='0.00',
            bourse_supervision_cap=0,
            rayan_rate=0,
            rayan_cap=0,
            tax_rate=0,
        )

        mocked_trade_commission_object.return_value = trade_commission_instance

        CashbackRepository().get_by_portfolio_broker_and_date(
            ddn_import_request.portfolio,
            get_default_broker(),
            date(2019, 8, 17),
        )

        Cashback.objects.create(
            start_date=date(1900, 8, 17),
            end_date=date(2100, 8, 17),
            portfolio=ddn_import_request.portfolio,
            cashback_rate=0.5,
            broker=get_default_broker(),
        )

        mocked_records.return_value = [
            {
                'security_symbol': determined_security_with_market.symbol,
                'security_symbol_12chars': '',
                'date_str': '1398/05/26',
                'buy_volume': 500,
                'sale_volume': 0,
                'buy_average_price': 20,
                'sale_average_price': 0,
                'broker_name': '',
                'broker_csd_code': '',
                'csd_transaction_id': 'IRP987654321',
            },
        ]

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()
        assert Buy.objects.count() == 1

        buy_instance = Buy.objects.first()
        assert buy_instance.broker == get_default_broker()
        assert buy_instance.total_value == 10000 * (
            1 + brokers_commission_rate
        ) - 10000 * (brokers_commission_rate * 0.5)
        assert buy_instance.cashback_amount == 10000 * (brokers_commission_rate * 0.5)

    @pytest.mark.django_db()
    @mock.patch('securities.price_v2.Price.get_price_of_security_for_a_date')
    def test_optionSettlementWithFaraBourseCharExistsInExcel_callDDNimporter_optionSettlementCreated(
        self,
        mocked_underlying_asset_price,
        mocked_records,
        ddn_import_request,
        insurer_security_900,
        commissions,
        broker,
    ):
        mocked_underlying_asset_price.return_value = 123

        ddn_security_fucking_symbol = 'ذ' + 'R' + insurer_security_900.symbol[1:]

        mocked_records.return_value = [
            {
                'security_symbol': ddn_security_fucking_symbol,
                'security_symbol_12chars': '',
                'date_str': '1398/05/26',
                'buy_volume': 0,
                'sale_volume': 10000,
                'buy_average_price': 0,
                'sale_average_price': 3939,
                'broker_name': broker.name,
                'broker_csd_code': broker.csd_code,
                'csd_transaction_id': 'IRP99993891',
            }
        ]

        assert BaseAction.objects.count() == 0
        TradeImportHandler(ddn_import_request).execute()
        assert BaseAction.objects.count() == 1
        assert OptionSettlement.objects.count() == 1
        option_settlement = OptionSettlement.objects.first()
        assert option_settlement.security == insurer_security_900
        assert option_settlement.underlying_asset_price == 123
        assert option_settlement.strike_price == 3939
