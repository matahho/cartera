from datetime import datetime

import pytest

from actions.withdrawals.models import Withdrawal
from balance.models import BalanceChange
from units.models import UnitsChange


class TestWithdrawalActionModel:
    @pytest.mark.django_db()
    def test_createWithdrawal_checkIfChangesCreatedWithCorrectValues_allOK(
        self, portfolio_with_change_data
    ):
        withdrawal = Withdrawal.objects.create_manual(
            datetime=datetime.now(),
            redemption_nav_per_unit=100,
            redeemed_units=200,
            portfolio=portfolio_with_change_data,
        )
        balance_change = BalanceChange.objects.last()
        units_change = UnitsChange.objects.last()

        assert (
            balance_change.change_amount
            == -withdrawal.redeemed_units * withdrawal.redemption_nav_per_unit
        )
        assert balance_change.change_amount <= 0

        assert units_change.volume_change == -withdrawal.redeemed_units
        assert units_change.volume_change <= 0

    @pytest.mark.django_db()
    def test_updateWithdrawal_checkIfNewChangeCreatedAndLastChangeDeleted_allOK(
        self, withdrawal
    ):
        balance_changes_count_before_update = BalanceChange.objects.all().count()
        units_changes_before_update = UnitsChange.objects.all().count()

        withdrawal.redeemed_units = 3000
        withdrawal.redemption_nav_per_unit = 1500
        withdrawal.save()

        balance_changes = BalanceChange.objects.all()
        last_balance_change = balance_changes.last()

        units_changes = UnitsChange.objects.all()
        last_units_change = units_changes.last()

        assert balance_changes.count() - balance_changes_count_before_update == 0
        assert units_changes.count() - units_changes_before_update == 0

        assert (
            last_balance_change.change_amount
            == -withdrawal.redeemed_units * withdrawal.redemption_nav_per_unit
        )
        assert last_units_change.volume_change == -withdrawal.redeemed_units

        assert last_balance_change.change_amount <= 0
        assert last_units_change.volume_change <= 0
