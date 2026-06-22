from datetime import datetime
from unittest import mock

import pytest

from actions.models import ActionTypeChoice
from actions.security_deposits.models import SecurityDeposit
from commissions.commission_calculator import DEFAULT_COMMISSIONS
from portfolios.preferences_utils import get_portfolio_preferences
from securities.models import SecurityChange
from units.models import UnitsChange


class TestSecurityDepositModel:
    @pytest.mark.django_db()
    def test_portfolioExists_createSecurityDeposit_securityChangeCreated(
        self, portfolio_with_change_data, determined_security
    ):
        security_deposit = SecurityDeposit.objects.create_manual(
            datetime=datetime.now(),
            total_paid_amount=100 * 200,
            deposit_volume=200,
            deposit_price=100,
            issuance_nav_per_unit=100,
            security=determined_security,
            portfolio=portfolio_with_change_data,
        )
        security_change = SecurityChange.objects.last()
        unit_change = UnitsChange.objects.last()

        assert security_change.volume_change == security_deposit.deposit_volume
        assert security_change.volume_change >= 0

        default_broker = get_portfolio_preferences(
            portfolio=portfolio_with_change_data.id,
            date=security_deposit.datetime.date(),
        ).default_broker
        assert security_deposit.broker == default_broker

        assert (
            unit_change.volume_change
            == security_deposit.deposit_volume
            * security_deposit.deposit_price
            / security_deposit.issuance_nav_per_unit
        )
        assert unit_change.volume_change >= 0

    @pytest.mark.django_db()
    def test_portfolioExists_createOptionSecurityDeposit_ChangesCreated(
        self, portfolio_with_change_data, call_security_1100
    ):
        security_deposit = SecurityDeposit.objects.create_manual(
            datetime=datetime.now(),
            total_paid_amount=100 * 200,
            deposit_volume=200,
            deposit_price=100,
            issuance_nav_per_unit=100,
            security=call_security_1100,
            portfolio=portfolio_with_change_data,
        )
        security_change = SecurityChange.objects.last()
        unit_change = UnitsChange.objects.last()

        assert security_change.volume_change == security_deposit.deposit_volume
        assert security_change.volume_change >= 0

        assert (
            unit_change.volume_change
            == security_deposit.deposit_volume
            * security_deposit.deposit_price
            / security_deposit.issuance_nav_per_unit
        )
        assert unit_change.volume_change >= 0

    @pytest.mark.django_db()
    def test_securityDepositExists_updateSecurityDeposit_checkChangesUpdatedCorrectly(
        self, security_deposit
    ):
        security_change_before_update = SecurityChange.objects.all().count()
        unit_change_before_update = UnitsChange.objects.all().count()

        security_deposit.deposit_volume = 3000
        security_deposit.save()

        security_changes = SecurityChange.objects.all()
        last_security_change = security_changes.last()

        units_changes = UnitsChange.objects.all()
        last_units_change = units_changes.last()

        assert security_changes.count() - security_change_before_update == 0

        assert last_security_change.volume_change == security_deposit.deposit_volume
        assert last_security_change.volume_change >= 0

        assert units_changes.count() - unit_change_before_update == 0

        assert (
            last_units_change.volume_change
            == security_deposit.deposit_volume
            * security_deposit.deposit_price
            / security_deposit.issuance_nav_per_unit
        )
        assert last_units_change.volume_change >= 0

    @pytest.mark.django_db()
    def test_noSecurityDepositExists_createNontradableSecurityDeposit_checkCreatedCorrectly(
        self, portfolio_with_change_data, call_security_1100
    ):
        security_deposit = SecurityDeposit.objects.create_manual(
            datetime=datetime.now(),
            deposit_volume=100,
            deposit_price=200,
            total_paid_amount=200 * 100,
            issuance_nav_per_unit=100,
            is_tradable=False,
            security=call_security_1100,
            portfolio=portfolio_with_change_data,
            uuid='19a81ad9-3a66-4a30-879d-d2aaa58bd8ff',
        )

        assert security_deposit.is_tradable is False

        security_change = SecurityChange.objects.last()

        assert security_change.is_tradable is False

    @mock.patch('securities.price_v2.Price.get_price_of_security_for_a_date')
    @pytest.mark.django_db()
    def test_securityDepositCreated_netCashFlowNotProvided_netCashFlowPopulatedCorrectly(
        self, mocked_price, portfolio_with_change_data, determined_security
    ):
        mocked_price.return_value = 2_000
        security_deposit = SecurityDeposit.objects.create_manual(
            datetime=datetime.now(),
            total_paid_amount=100 * 200,
            deposit_volume=200,
            deposit_price=100,
            issuance_nav_per_unit=100,
            security=determined_security,
            portfolio=portfolio_with_change_data,
        )
        commission_obj = DEFAULT_COMMISSIONS.get(
            determined_security.security_type, DEFAULT_COMMISSIONS['default']
        )
        commission_rate = commission_obj.get(ActionTypeChoice.SALE, 0).get_total_rate()
        net_cash_flow = 200 * 2_000 * (1 - commission_rate)
        assert security_deposit.net_cash_flow == pytest.approx(net_cash_flow, abs=1)

    @mock.patch('securities.price_v2.Price.get_price_of_security_for_a_date')
    @pytest.mark.django_db()
    def test_securityDepositCreated_negativeVolumeProvided_allOK(
        self, mocked_price, portfolio_with_change_data, determined_security
    ):
        mocked_price.return_value = 2_000
        security_deposit = SecurityDeposit.objects.create_manual(
            datetime=datetime.now(),
            total_paid_amount=100 * 200,
            deposit_volume=-200,
            deposit_price=100,
            issuance_nav_per_unit=100,
            security=determined_security,
            portfolio=portfolio_with_change_data,
        )
        commission_obj = DEFAULT_COMMISSIONS.get(
            determined_security.security_type, DEFAULT_COMMISSIONS['default']
        )
        commission_rate = commission_obj.get(ActionTypeChoice.SALE, 0).get_total_rate()
        net_cash_flow = (200 * 2_000 * (1 + commission_rate)) * -1
        assert security_deposit.net_cash_flow == pytest.approx(net_cash_flow, abs=1)
