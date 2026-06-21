from datetime import datetime

import pytest

from actions.security_withdrawals.models import SecurityWithdrawal
from portfolios.preferences_utils import get_portfolio_preferences
from securities.models import SecurityChange
from units.models import UnitsChange


class TestSecurityWithdrawalModel:
    @pytest.mark.django_db()
    def test_portfolioExists_createSecurityWithdrawal_securityChangeCreated(
        self, portfolio_with_change_data, determined_security
    ):
        security_withdrawal = SecurityWithdrawal.objects.create_manual(
            datetime=datetime.now(),
            withdrawal_volume=200,
            withdrawal_price=100,
            security=determined_security,
            portfolio=portfolio_with_change_data,
            redemption_nav_per_unit=100,
        )
        security_change = SecurityChange.objects.last()
        unit_change = UnitsChange.objects.last()
        assert (
            security_change.volume_change == security_withdrawal.withdrawal_volume * -1
        )
        assert security_change.volume_change <= 0

        default_broker = get_portfolio_preferences(
            portfolio=portfolio_with_change_data.id,
            date=security_withdrawal.datetime.date(),
        ).default_broker
        assert security_withdrawal.broker == default_broker

        assert (
            unit_change.volume_change
            == security_withdrawal.withdrawal_volume
            * security_withdrawal.withdrawal_price
            / security_withdrawal.redemption_nav_per_unit
            * -1
        )
        assert unit_change.volume_change <= 0

    @pytest.mark.django_db()
    def test_portfolioExists_createOptionSecurityWithdrawal_ChangesCreated(
        self, portfolio_with_change_data, put_security_900
    ):
        security_withdrawal = SecurityWithdrawal.objects.create_manual(
            datetime=datetime.now(),
            withdrawal_volume=200,
            withdrawal_price=100,
            security=put_security_900,
            portfolio=portfolio_with_change_data,
            redemption_nav_per_unit=100,
        )
        security_change = SecurityChange.objects.last()
        unit_change = UnitsChange.objects.last()

        assert (
            security_change.volume_change == security_withdrawal.withdrawal_volume * -1
        )
        assert security_change.volume_change <= 0

        assert (
            unit_change.volume_change
            == security_withdrawal.withdrawal_volume
            * security_withdrawal.withdrawal_price
            / security_withdrawal.redemption_nav_per_unit
            * -1
        )
        assert unit_change.volume_change <= 0

    @pytest.mark.django_db()
    def test_securityWithdrawalExists_updateSecurityDeposit_checkChangesUpdatedCorrectly(
        self, security_withdrawal
    ):
        security_change_before_update = SecurityChange.objects.all().count()
        units_change_before_update = UnitsChange.objects.all().count()

        security_withdrawal.withdrawal_volume = 3000
        security_withdrawal.save()

        security_changes = SecurityChange.objects.all()
        last_security_change = security_changes.last()

        units_changes = UnitsChange.objects.all()
        last_units_change = units_changes.last()

        assert security_changes.count() - security_change_before_update == 0

        assert (
            last_security_change.volume_change
            == security_withdrawal.withdrawal_volume * -1
        )
        assert last_security_change.volume_change <= 0

        assert units_changes.count() - units_change_before_update == 0

        assert (
            last_units_change.volume_change
            == security_withdrawal.withdrawal_volume
            * -1
            * security_withdrawal.withdrawal_price
            / security_withdrawal.redemption_nav_per_unit
        )
        assert last_units_change.volume_change <= 0
