from datetime import datetime

import pytest

from actions.deposits.models import Deposit
from balance.models import BalanceChange
from units.models import UnitsChange


class TestDepositActionModel:
    @pytest.mark.django_db()
    def test_createDeposit_checkIfChangesCreatedWithCorrectValues_allOK(
        self, portfolio_with_change_data
    ):
        deposit = Deposit.objects.create_manual(
            datetime=datetime.now(),
            issuance_nav_per_unit=100,
            issued_units=200,
            portfolio=portfolio_with_change_data,
        )
        balance_change = BalanceChange.objects.last()
        units_change = UnitsChange.objects.last()

        assert (
            balance_change.change_amount
            == deposit.issued_units * deposit.issuance_nav_per_unit
        )
        assert balance_change.change_amount >= 0

        assert units_change.volume_change == deposit.issued_units
        assert units_change.volume_change >= 0

    @pytest.mark.django_db()
    def test_updateDeposit_checkIfNewChangeCreatedAndLastChangeDeleted_allOK(
        self, deposit
    ):
        balance_changes_count_before_update = BalanceChange.objects.all().count()
        units_changes_before_update = UnitsChange.objects.all().count()

        deposit.issued_units = 3000
        deposit.issuance_nav_per_unit = 1500
        deposit.save()

        balance_changes = BalanceChange.objects.all()
        last_balance_change = balance_changes.last()

        units_changes = UnitsChange.objects.all()
        last_units_change = units_changes.last()

        assert balance_changes.count() - balance_changes_count_before_update == 0
        assert units_changes.count() - units_changes_before_update == 0

        assert (
            last_balance_change.change_amount
            == deposit.issued_units * deposit.issuance_nav_per_unit
        )
        assert last_units_change.volume_change == deposit.issued_units

        assert last_balance_change.change_amount >= 0
        assert last_units_change.volume_change >= 0
