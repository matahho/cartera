from datetime import datetime

import pytest

from actions.sales.models import Sale
from balance.models import BalanceChange
from securities.models import SecurityChange, OptionValueChange


class TestSaleActionModel:
    @pytest.mark.django_db()
    def test_createSale_checkIfChangesCreatedWithCorrectValues_allOK(
        self, portfolio_with_change_data, determined_security
    ):
        sale = Sale.objects.create_manual(
            datetime=datetime.now(),
            inoperative_price=100,
            volume=200,
            total_value=100 * 200,
            security=determined_security,
            portfolio=portfolio_with_change_data,
        )
        balance_change = BalanceChange.objects.last()
        security_change = SecurityChange.objects.last()
        option_value_change = OptionValueChange.objects.first()

        assert balance_change.change_amount == sale.total_value
        assert balance_change.change_amount >= 0

        assert security_change.volume_change == -sale.volume
        assert security_change.volume_change <= 0

        assert option_value_change is None

    @pytest.mark.django_db()
    def test_createSaleForOption_checkIfChangesCreatedWithCorrectValues_allOK(
        self, portfolio_with_change_data, put_security
    ):
        sale = Sale.objects.create_manual(
            datetime=datetime.now(),
            inoperative_price=100,
            volume=200,
            total_value=100 * 200,
            security=put_security,
            portfolio=portfolio_with_change_data,
        )
        balance_change = BalanceChange.objects.last()
        security_change = SecurityChange.objects.last()
        option_value_change = OptionValueChange.objects.last()

        assert balance_change.change_amount == sale.total_value
        assert balance_change.change_amount >= 0

        assert security_change.volume_change == -sale.volume
        assert security_change.volume_change <= 0

        assert option_value_change.value_change == -sale.total_value
        assert option_value_change.value_change < 0

    @pytest.mark.django_db()
    def test_updateSale_checkIfNewChangeCreatedAndLastChangeDeleted_allOK(self, sale):
        balance_changes_count_before_update = BalanceChange.objects.all().count()
        security_change_before_update = SecurityChange.objects.all().count()

        sale.volume = 3000
        sale.total_value = 1500 * 3000
        sale.save()

        balance_changes = BalanceChange.objects.all()
        last_balance_change = balance_changes.last()

        security_change = SecurityChange.objects.all()
        last_security_change = security_change.last()

        assert balance_changes.count() - balance_changes_count_before_update == 0
        assert security_change.count() - security_change_before_update == 0

        assert last_balance_change.change_amount == sale.total_value
        assert last_security_change.volume_change == -sale.volume

        assert last_balance_change.change_amount >= 0
        assert last_security_change.volume_change <= 0
