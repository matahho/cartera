from unittest import mock
from unittest.mock import patch

import pytest
from django.utils import timezone
from model_bakery import baker

from action_importers.base_excel_importer import (
    DaraSecurityTypeChoices,
    _CSDSecurityResolver,
)
from action_importers.dara.dara_handler import DaraHandler
from action_importers.dara.excel_importer import CSDAssetType
from action_importers.dara.models import ImportStatusChoices
from action_importers.exceptions import (
    DuplicateImportRequestError,
    ImporterUnknownError,
)
from actions.models import BaseAction
from actions.security_deposits.models import SecurityDeposit
from notifications.models import UserNotification
from portfolios.preferences_utils import get_portfolio_preferences
from securities.models import Security
from securities.models.security import SecurityTypeChoices
from units.models import UnitsChange


class TestDaraExcelImporter:

    @mock.patch(
        'action_importers.dara.excel_importer.DaraExcelImporter._convert_file_to_json'
    )
    @pytest.mark.django_db()
    def test_noActionExists_importActionUsingDaraimporter_allCreatedCorrectly(
        self,
        mocked_records,
        mocked_empty_core_meetings_api,
        dara_import_request,
        ddn_securities,
        dara_json_records,
        brokers,
    ):
        mocked_records.return_value = dara_json_records

        assert BaseAction.objects.count() == 0
        DaraHandler(dara_import_request).execute()

        assert BaseAction.objects.count() == 20
        assert SecurityDeposit.objects.count() == 20
        for security_deposit in SecurityDeposit.objects.all():
            assert security_deposit.datetime.date() == dara_import_request.apply_date

    @mock.patch(
        'action_importers.dara.excel_importer.DaraExcelImporter._convert_file_to_json'
    )
    @pytest.mark.django_db()
    def test_manyBrokerExists_importActionUsingDaraimporter_securityDepositCreatedWithBroker(
        self,
        mocked_records,
        mocked_empty_core_meetings_api,
        dara_import_request,
        ddn_securities,
        dara_json_records,
        brokers,
    ):
        dara_json_records[0]['broker_name'] = brokers[0].name
        dara_json_records[1]['broker_name'] = brokers[1].name
        mocked_records.return_value = dara_json_records[:2]

        DaraHandler(dara_import_request).execute()

        assert SecurityDeposit.objects.count() == 2
        SecurityDeposit.objects.first().broker == brokers[0]
        assert SecurityDeposit.objects.last().broker == brokers[1]

    @mock.patch(
        'action_importers.dara.excel_importer.DaraExcelImporter._convert_file_to_json'
    )
    @pytest.mark.django_db()
    def test_brokerNameContainsHalfSpace_importActionUsingDaraImporter_existingBrokerAssigned(
        self,
        mocked_records,
        mocked_empty_core_meetings_api,
        dara_import_request,
        ddn_securities,
        brokers,
    ):
        mocked_records.return_value = [
            {
                'security_symbol': ddn_securities[0].symbol,
                'security_deposit_volume': 50,
                'total_paid': 500,
                'asset_type': CSDAssetType.NORMAL,
                'broker_name': brokers[0].name.replace(' ', '\u200c'),
            }
        ]

        DaraHandler(dara_import_request).execute()

        assert SecurityDeposit.objects.count() == 1
        assert SecurityDeposit.objects.first().broker == brokers[0]

    @pytest.mark.django_db()
    @mock.patch(
        'action_importers.dara.excel_importer.DaraExcelImporter._validate_and_get_rows_from_excel_file'
    )
    def test_noActionExists_importActionContainingNoneInTotalPaid_errorSavedCorrectly(
        self,
        mocked_rows,
        snapshot,
        mocked_empty_core_meetings_api,
        dara_import_request,
        ddn_securities,
        dara_json_rows_with_none_total_paid,
    ):
        mocked_rows.return_value = dara_json_rows_with_none_total_paid

        assert BaseAction.objects.count() == 0
        DaraHandler(dara_import_request).execute()

        assert BaseAction.objects.count() == 0
        dara_import_request.refresh_from_db()
        assert snapshot == dara_import_request.error_message

    @pytest.mark.django_db()
    @mock.patch(
        'action_importers.dara.excel_importer.DaraExcelImporter._convert_file_to_json'
    )
    def test_noActionExists_importActionUsingDaraimporterContainingBonusShareSecurity_allCreatedCorrectly(
        self,
        mocked_records,
        mocked_empty_core_meetings_api,
        dara_import_request,
        ddn_securities,
        dara_json_records,
    ):
        dara_json_records[0][
            'security_symbol'
        ] += _CSDSecurityResolver.BONUS_SHARE_SYMBOL_LAST_CHAR
        dara_json_records[0]['total_paid'] = 0

        mocked_records.return_value = dara_json_records[:1]

        mocked_close_price = 150
        with patch(
            'securities.price_v2.Price.get_price_of_security_for_a_date'
        ) as mock_get_price:
            mock_get_price.return_value = mocked_close_price
            assert BaseAction.objects.count() == 0
            DaraHandler(dara_import_request).execute()

            assert BaseAction.objects.count() == 1
            assert SecurityDeposit.objects.count() == 1

            security_deposit = SecurityDeposit.objects.first()
            assert security_deposit.datetime.date() == dara_import_request.apply_date
            assert not security_deposit.is_tradable
            assert security_deposit.total_paid_amount == (
                mocked_close_price * dara_json_records[0]['security_deposit_volume']
            )

    @pytest.mark.django_db()
    @mock.patch(
        'action_importers.dara.excel_importer.DaraExcelImporter._convert_file_to_json'
    )
    def test_noActionExists_importActionUsingDaraimporterContainingOnlyOneSecurity_allCreatedCorrectly(
        self,
        mocked_records,
        mocked_empty_core_meetings_api,
        dara_import_request,
        ddn_securities,
        dara_json_records,
    ):
        mocked_records.return_value = dara_json_records[:1]

        assert BaseAction.objects.count() == 0
        DaraHandler(dara_import_request).execute()

        assert BaseAction.objects.count() == 1
        assert SecurityDeposit.objects.count() == 1

        security_deposit = SecurityDeposit.objects.first()
        assert security_deposit.datetime.date() == dara_import_request.apply_date
        assert security_deposit.is_tradable

    @pytest.mark.django_db()
    @mock.patch(
        'action_importers.dara.excel_importer.DaraExcelImporter._convert_file_to_json'
    )
    def test_noActionExists_importActionUsingDaraimporterContainingAFaraBourseSecurity_allCreatedCorrectly(
        self,
        mocked_records,
        mocked_empty_core_meetings_api,
        dara_import_request,
        ddn_securities,
        dara_json_records,
    ):
        dara_json_records[0]['security_symbol'] = (
            _CSDSecurityResolver.FARABOURSE_ETF_SYMBOL_FIRST_CHARS
            + dara_json_records[0]['security_symbol']
        )

        mocked_records.return_value = dara_json_records[:1]

        assert BaseAction.objects.count() == 0
        DaraHandler(dara_import_request).execute()

        assert BaseAction.objects.count() == 1
        assert SecurityDeposit.objects.count() == 1

        security_deposit = SecurityDeposit.objects.first()
        assert security_deposit.datetime.date() == dara_import_request.apply_date
        assert security_deposit.is_tradable

    @pytest.mark.django_db()
    @pytest.mark.parametrize(
        'raw_symbol,dara_security_type',
        [
            ('Cunluck', DaraSecurityTypeChoices.SECURITY),
            (
                _CSDSecurityResolver.FARABOURSE_SYMBOL_FIRST_CHAR + 'Cunluck',
                DaraSecurityTypeChoices.FARABOURSE_ETF,
            ),
            (
                _CSDSecurityResolver.FARABOURSE_ETF_SYMBOL_FIRST_CHARS + 'Cunluck',
                DaraSecurityTypeChoices.FARABOURSE_ETF,
            ),
            (
                'Cunluck' + _CSDSecurityResolver.BONUS_SHARE_SYMBOL_LAST_CHAR,
                DaraSecurityTypeChoices.BONUS_SHARE,
            ),
        ],
    )
    def test_getSecurity_optionSettlementPrefixAfterCsdNormalization_returnsSecurity(
        self,
        raw_symbol,
        dara_security_type,
        call_security_1100,
    ):
        security, resolved_dara_security_type = (
            _CSDSecurityResolver().get_security_by_symbol(raw_symbol)
        )

        assert security == call_security_1100
        assert resolved_dara_security_type == dara_security_type

    @pytest.mark.django_db()
    @mock.patch(
        'action_importers.dara.excel_importer.DaraExcelImporter._convert_file_to_json'
    )
    def test_daraRequestExists_daraExecutedCorrectly_successNotificationCreated(
        self,
        mocked_records,
        mocked_empty_core_meetings_api,
        dara_import_request,
        ddn_securities,
        dara_json_records,
        snapshot,
        commissions,
    ):
        mocked_records.return_value = dara_json_records

        DaraHandler(dara_import_request).execute()
        assert UserNotification.objects.count() == 1
        notif = UserNotification.objects.filter(
            portfolio=dara_import_request.portfolio
        ).first()
        snapshot.assert_match(notif.content)

    @pytest.mark.django_db()
    @mock.patch(
        'action_importers.dara.excel_importer.DaraExcelImporter._convert_file_to_json'
    )
    def test_daraRequestExistsForAPortfolioWhichMultipleUsersHaveAccessToIt_daraExecutedCorrectly_successNotificationCreated(  # NoQA
        self,
        mocked_records,
        mocked_empty_core_meetings_api,
        dara_import_request,
        ddn_securities,
        dara_json_records,
        snapshot,
        commissions,
        single_portfolio,
        single_portfolio_multiple_users,
    ):
        mocked_records.return_value = dara_json_records

        assert UserNotification.objects.count() == 0
        DaraHandler(dara_import_request).execute()

        notif = UserNotification.objects.filter(
            portfolio=dara_import_request.portfolio
        ).first()
        snapshot.assert_match(notif.content)

        user_notifications = UserNotification.objects.filter(portfolio=single_portfolio)
        for user in single_portfolio_multiple_users:
            assert user_notifications.filter(user=user).count() == 1

    @pytest.mark.django_db()
    @mock.patch(
        'action_importers.dara.excel_importer.DaraExcelImporter._convert_file_to_json'
    )
    def test_daraRequestExists_daraExecutionFails_failNotificationCreated(
        self,
        mocked_records,
        dara_import_request,
        ddn_securities,
        dara_json_records,
        snapshot,
        commissions,
        single_portfolio,
        single_portfolio_multiple_users,
    ):
        mocked_records.return_value = dara_json_records
        mocked_records.return_value[5]['security_symbol'] = 'Random'

        DaraHandler(dara_import_request).execute()
        notif = UserNotification.objects.filter(
            portfolio=dara_import_request.portfolio
        ).first()
        assert SecurityDeposit.objects.count() == 0
        snapshot.assert_match(notif.content)

        user_notifications = UserNotification.objects.filter(portfolio=single_portfolio)
        for user in single_portfolio_multiple_users:
            assert user_notifications.filter(user=user).count() == 1

    @pytest.mark.django_db()
    @mock.patch(
        'action_importers.dara.excel_importer.DaraExcelImporter._convert_file_to_json'
    )
    def test_someActionsCreatedUsingDaraImporter_tryToDeleteAllInABlink_deletedCorrectlyUsingTracingNumber(
        self,
        mocked_records,
        mocked_empty_core_meetings_api,
        single_portfolio,
        dara_import_request,
        ddn_securities,
        dara_json_records,
        commissions,
    ):
        mocked_records.return_value = dara_json_records

        assert BaseAction.objects.count() == 0
        DaraHandler(dara_import_request).execute()

        assert BaseAction.objects.count() == 20
        assert SecurityDeposit.objects.count() == 20

        SecurityDeposit.objects.create_manual(
            portfolio=single_portfolio,
            deposit_volume=2000,
            deposit_price=2000,
            total_paid_amount=2000 * 2000,
            issuance_nav_per_unit=100,
            security=Security.objects.first(),
            datetime=timezone.now() - timezone.timedelta(days=3),
        )

        BaseAction.objects.filter(tracing_number=dara_import_request.uuid).delete()
        assert BaseAction.objects.count() == 1

    @pytest.mark.django_db()
    @mock.patch(
        'action_importers.dara.excel_importer.DaraExcelImporter._convert_file_to_json'
    )
    def test_noActionExists_importActionsUsingDaraimporterWithNoSecuritySymbol_noActionCreated(
        self,
        mocked_records,
        dara_import_request,
        ddn_securities,
        dara_json_records,
        snapshot,
        commissions,
    ):
        mocked_records.return_value = dara_json_records
        mocked_records.return_value[5]['security_symbol'] = ''

        assert BaseAction.objects.count() == 0
        DaraHandler(dara_import_request).execute()

        assert BaseAction.objects.count() == 0
        snapshot.assert_match(dara_import_request.error_message)

    @pytest.mark.django_db()
    @mock.patch(
        'action_importers.dara.excel_importer.DaraExcelImporter._convert_file_to_json'
    )
    def test_noActionExists_importActionsUsingDaraimporterWithWrongVolume_noActionCreated(
        self,
        mocked_records,
        dara_import_request,
        ddn_securities,
        dara_json_records,
        snapshot,
        commissions,
    ):
        mocked_records.return_value = dara_json_records
        mocked_records.return_value[5]['security_deposit_volume'] = 0

        assert BaseAction.objects.count() == 0
        DaraHandler(dara_import_request).execute()

        assert BaseAction.objects.count() == 0
        snapshot.assert_match(dara_import_request.error_message)

        mocked_records.return_value[5]['security_deposit_volume'] = -1000
        DaraHandler(dara_import_request).execute()
        assert BaseAction.objects.count() == 0
        snapshot.assert_match(dara_import_request.error_message)

    @pytest.mark.django_db()
    @mock.patch(
        'action_importers.dara.excel_importer.DaraExcelImporter._convert_file_to_json'
    )
    def test_noActionExists_importActionsUsingDaraimporterWithWrongPrice_noActionCreated(
        self,
        mocked_records,
        dara_import_request,
        ddn_securities,
        dara_json_records,
        snapshot,
        commissions,
    ):
        mocked_records.return_value = dara_json_records
        mocked_records.return_value[5]['total_paid'] = -1000

        assert BaseAction.objects.count() == 0
        DaraHandler(dara_import_request).execute()

        assert BaseAction.objects.count() == 0
        snapshot.assert_match(dara_import_request.error_message)

    @pytest.mark.django_db()
    @mock.patch(
        'action_importers.dara.excel_importer.DaraExcelImporter._convert_file_to_json'
    )
    def test_DaraRequestImportedBefore_tryToCreateItAgain_failed(
        self,
        mocked_records,
        mocked_empty_core_meetings_api,
        dara_import_request,
        ddn_securities,
        dara_json_records,
        commissions,
        snapshot,
    ):
        mocked_records.return_value = dara_json_records

        assert BaseAction.objects.count() == 0
        DaraHandler(dara_import_request).execute()

        assert BaseAction.objects.count() == 20
        assert SecurityDeposit.objects.count() == 20

        with pytest.raises(DuplicateImportRequestError) as e:
            DaraHandler(dara_import_request).execute()

        snapshot.assert_match(str(e.value))
        assert BaseAction.objects.count() == 20

    @pytest.mark.django_db()
    @mock.patch(
        'action_importers.dara.excel_importer.DaraExcelImporter._convert_file_to_json'
    )
    def test_noActionExists_tryToImportDaraExcelWithMultipleErrors_allExceptionsReturned(
        self,
        mocked_records,
        dara_import_request,
        ddn_securities,
        dara_json_records,
        snapshot,
        commissions,
    ):
        mocked_records.return_value = dara_json_records

        mocked_records.return_value[5]['security_deposit_volume'] = 0
        mocked_records.return_value[5]['total_paid'] = -1000

        mocked_records.return_value[10]['security_deposit_volume'] = 0
        mocked_records.return_value[10]['total_paid'] = -1

        assert BaseAction.objects.count() == 0
        DaraHandler(dara_import_request).execute()

        snapshot.assert_match(dara_import_request.error_message)

    @pytest.mark.django_db()
    @mock.patch(
        'action_importers.dara.excel_importer.DaraExcelImporter._convert_file_to_json'
    )
    def test_noActionExists_daraImporterFaceWithUnexpectedExceptionInBaseActionSaveMethod_handlerMarkRequestAsFailed(
        self,
        mocked_records,
        single_portfolio,
        ddn_securities,
        dara_json_records,
        dara_import_request,
        snapshot,
        commissions,
        single_portfolio_multiple_users,
    ):
        mocked_records.return_value = dara_json_records
        assert UserNotification.objects.count() == 0

        with mock.patch('actions.models.BaseAction.save', side_effect=ValueError):

            assert BaseAction.objects.count() == 0
            with pytest.raises(ImporterUnknownError):
                DaraHandler(dara_import_request).execute()
            assert BaseAction.objects.count() == 0

            for user in single_portfolio_multiple_users:
                assert UserNotification.objects.filter(user=user).count() == 1

        assert dara_import_request.status == ImportStatusChoices.FAIL
        snapshot.assert_match(dara_import_request.error_message)

    @pytest.mark.django_db()
    @mock.patch(
        'action_importers.dara.excel_importer.DaraExcelImporter._convert_file_to_json'
    )
    def test_noActionExists_importActionUsingDaraimporter_unitsCalculateCorrectly(
        self,
        mocked_records,
        mocked_empty_core_meetings_api,
        dara_import_request,
        ddn_securities,
        dara_json_records,
    ):
        dara_import_request.issuance_nav_per_unit = 5
        dara_json_record = [dara_json_records[0]]
        mocked_records.return_value = dara_json_record

        DaraHandler(dara_import_request).execute()

        assert SecurityDeposit.objects.count() == 1
        assert UnitsChange.objects.count() == 1
        assert (
            UnitsChange.objects.get(
                portfolio=dara_import_request.portfolio
            ).volume_change
            == 1000 / 5
        )

    @pytest.mark.django_db()
    @mock.patch(
        'action_importers.dara.excel_importer.DaraExcelImporter._convert_file_to_json'
    )
    def test_noActionExists_importActionsUsingDaraimporter_queryOnSecurityCoverBonusShareSymbolCorrectly(
        self,
        mocked_records,
        mocked_empty_core_meetings_api,
        dara_import_request,
        ddn_securities,
        brokers,
    ):
        baker.make(
            'securities.Security',
            symbol='شپنا',
            symbol_12chars='IRO1PNES0001',
            industry_code=1,
            security_type=SecurityTypeChoices.STOCK,
        )

        the_security = Security.objects.get(symbol__exact='شپنا')
        bonus_security_symbol = 'شپناج'

        mocked_records.return_value = [
            {
                'security_symbol': bonus_security_symbol,
                'security_deposit_volume': 100,
                'total_paid': 1000,
                'asset_type': CSDAssetType.NORMAL,
                'broker_name': brokers[1].name,
            }
        ]

        assert BaseAction.objects.count() == 0
        DaraHandler(dara_import_request).execute()

        assert BaseAction.objects.count() == 1
        assert SecurityDeposit.objects.first().security == the_security

    @pytest.mark.django_db()
    @mock.patch(
        'action_importers.dara.excel_importer.DaraExcelImporter._convert_file_to_json'
    )
    def test_noActionExists_importActionsUsingDaraimporter_queryOnSecurityCoverAlternativeETFSymbolCorrectly(
        self,
        mocked_records,
        mocked_empty_core_meetings_api,
        dara_import_request,
        ddn_securities,
        broker,
    ):
        baker.make(
            'securities.Security',
            symbol='اطلس',
            symbol_12chars='IRO1PNES0002',
            industry_code=1,
            security_type=SecurityTypeChoices.FUND,
        )

        the_security = Security.objects.get(symbol__exact='اطلس')
        alternative_etf_symbol = 'ذژاطلس'

        mocked_records.return_value = [
            {
                'security_symbol': alternative_etf_symbol,
                'security_deposit_volume': 50,
                'total_paid': 500,
                'asset_type': CSDAssetType.NORMAL,
                'broker_name': broker.name,
            }
        ]

        assert BaseAction.objects.count() == 0
        DaraHandler(dara_import_request).execute()

        assert BaseAction.objects.count() == 1
        assert SecurityDeposit.objects.first().security == the_security

    @pytest.mark.django_db()
    @mock.patch(
        'action_importers.dara.excel_importer.DaraExcelImporter._convert_file_to_json'
    )
    def test_noActionExists_importActionsUsingDaraimporter_queryOnSecurityCoverCommodityETFSymbolCorrectly(
        self,
        mocked_records,
        mocked_empty_core_meetings_api,
        dara_import_request,
        ddn_securities,
        broker,
    ):
        baker.make(
            'securities.Security',
            symbol='اطلس',
            symbol_12chars='IRO1PNES0002',
            industry_code=1,
            security_type=SecurityTypeChoices.FUND,
        )

        the_security = Security.objects.get(symbol__exact='اطلس')
        alternative_etf_symbol = 'گژاطلس'
        mocked_records.return_value = [
            {
                'security_symbol': alternative_etf_symbol,
                'security_deposit_volume': 50,
                'total_paid': 500,
                'asset_type': CSDAssetType.NORMAL,
                'broker_name': broker.name,
            }
        ]

        assert BaseAction.objects.count() == 0
        DaraHandler(dara_import_request).execute()

        assert BaseAction.objects.count() == 1
        assert SecurityDeposit.objects.first().security == the_security

    @pytest.mark.django_db()
    @mock.patch(
        'action_importers.dara.excel_importer.DaraExcelImporter._convert_file_to_json'
    )
    def test_daraImporterIsCalled_writingOptionExistsInExcelReport_depositWithNegativeVolumeAdded(
        self,
        mocked_records,
        mocked_empty_core_meetings_api,
        dara_import_request,
        ddn_securities,
        dara_json_records,
        call_security_1100,
        broker,
    ):
        mocked_records.return_value = [
            {
                'security_symbol': call_security_1100.symbol,
                'security_deposit_volume': 50,
                'total_paid': 500,
                'asset_type': CSDAssetType.OPTION_WRITE,
                'broker_name': broker.name,
            }
        ]

        assert BaseAction.objects.count() == 0
        DaraHandler(dara_import_request).execute()

        assert BaseAction.objects.count() == 1
        assert SecurityDeposit.objects.count() == 1

        security_deposit = SecurityDeposit.objects.first()

        assert security_deposit.deposit_volume == -50

    @pytest.mark.django_db()
    @mock.patch(
        'action_importers.dara.excel_importer.DaraExcelImporter._convert_file_to_json'
    )
    def test_dataWithUnexpectedErrorExists_daraImporterExecuted_unknownErrorLoggedWithRowNumber(
        self,
        mocked_records,
        mocked_empty_core_meetings_api,
        dara_import_request,
        ddn_securities,
        dara_json_records,
        call_security_1100,
        snapshot,
        brokers,
    ):
        mocked_records.return_value = [
            {
                'security_symbol': call_security_1100.symbol,
                'security_deposit_volume': 1,
                'total_paid': 500_000_000_000_000,
                'asset_type': CSDAssetType.OPTION_WRITE,
                'broker_name': brokers[0].name,
            },
            {
                'security_symbol': call_security_1100.symbol,
                'security_deposit_volume': 1,
                'total_paid': 5,
                'asset_type': CSDAssetType.OPTION_WRITE,
                'broker_name': brokers[1].name,
            },
        ]
        with pytest.raises(ImporterUnknownError):
            DaraHandler(dara_import_request).execute()
        dara_import_request.refresh_from_db()
        assert dara_import_request.error_message == snapshot
        assert dara_import_request.status == ImportStatusChoices.FAIL
        assert BaseAction.objects.count() == 0

    @mock.patch(
        'action_importers.dara.excel_importer.DaraExcelImporter._convert_file_to_json'
    )
    @pytest.mark.django_db()
    def test_manyBrokerExists_importActionWithInvalidBrokerName_defaultBrokerChosedForTheSecurityDeposit(
        self,
        mocked_records,
        mocked_empty_core_meetings_api,
        dara_import_request,
        ddn_securities,
        dara_json_records,
    ):
        mocked_records.return_value = [
            {
                'security_symbol': ddn_securities[0].symbol,
                'security_deposit_volume': 50,
                'total_paid': 500,
                'asset_type': CSDAssetType.NORMAL,
                'broker_name': 'Random-Incorrect-Broker-Name',
            }
        ]

        DaraHandler(dara_import_request).execute()
        assert BaseAction.objects.count() == 1
        dara_import_request.refresh_from_db()
        created_security_deposit = SecurityDeposit.objects.first()
        assert (
            created_security_deposit.broker
            == get_portfolio_preferences(
                portfolio=dara_import_request.portfolio,
                date=dara_import_request.apply_date,
            ).default_broker
        )

    @mock.patch(
        'action_importers.dara.excel_importer.DaraExcelImporter._convert_file_to_json'
    )
    @pytest.mark.django_db()
    def test_manyBrokerExists_importActionWithoutBrokerName_defaultBrokerChosedForTheSecurityDeposit(
        self,
        mocked_records,
        mocked_empty_core_meetings_api,
        dara_import_request,
        ddn_securities,
        dara_json_records,
        snapshot,
    ):

        mocked_records.return_value = [
            {
                'security_symbol': ddn_securities[0].symbol,
                'security_deposit_volume': 50,
                'total_paid': 500,
                'asset_type': CSDAssetType.NORMAL,
                'broker_name': '',
            }
        ]

        DaraHandler(dara_import_request).execute()

        assert BaseAction.objects.count() == 1
        dara_import_request.refresh_from_db()

        created_security_deposit = SecurityDeposit.objects.first()
        assert (
            created_security_deposit.broker
            == get_portfolio_preferences(
                portfolio=dara_import_request.portfolio,
                date=dara_import_request.apply_date,
            ).default_broker
        )
