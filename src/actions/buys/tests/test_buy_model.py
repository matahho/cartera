from datetime import datetime

import pytest

from actions.buys.models import Buy
from actions.models import ActorChoice
from balance.models import BalanceChange
from securities.models import SecurityChange, OptionValueChange


class TestBuyActionModel:
    @pytest.mark.django_db()
    def test_createBuy_checkIfChangesCreatedWithCorrectValues_allOK(
        self, portfolio_with_change_data, determined_security
    ):
        buy = Buy.objects.create_with_explicit_actor(
            actor=ActorChoice.MANUAL,
            datetime=datetime.now(),
            total_value=100 * 200,
            volume=200,
            inoperative_price=100,
            security=determined_security,
            portfolio=portfolio_with_change_data,
        )
        balance_change = BalanceChange.objects.last()
        security_change = SecurityChange.objects.last()
        option_value_change = OptionValueChange.objects.first()

        assert balance_change.change_amount == -buy.total_value
        assert balance_change.change_amount <= 0

        assert security_change.volume_change == buy.volume
        assert security_change.volume_change >= 0

        assert option_value_change is None

    @pytest.mark.django_db()
    def test_createBuyForOption_checkIfChangesCreatedWithCorrectValues_allOK(
        self, portfolio_with_change_data, call_security
    ):
        buy = Buy.objects.create_with_explicit_actor(
            actor=ActorChoice.MANUAL,
            datetime=datetime.now(),
            total_value=100 * 200,
            volume=200,
            inoperative_price=100,
            security=call_security,
            portfolio=portfolio_with_change_data,
        )
        balance_change = BalanceChange.objects.last()
        security_change = SecurityChange.objects.last()
        option_value_change = OptionValueChange.objects.last()

        assert balance_change.change_amount == -buy.total_value
        assert balance_change.change_amount <= 0

        assert security_change.volume_change == buy.volume
        assert security_change.volume_change >= 0

        assert option_value_change.value_change == buy.total_value
        assert option_value_change.value_change > 0

    @pytest.mark.django_db()
    def test_updateBuy_checkIfNewChangeCreatedAndLastChangeDeleted_allOK(self, buy):
        balance_changes_count_before_update = BalanceChange.objects.all().count()
        security_change_before_update = SecurityChange.objects.all().count()

        buy.volume = 3000
        buy.total_value = 1500 * 3000
        buy.save()

        balance_changes = BalanceChange.objects.all()
        last_balance_change = balance_changes.last()

        security_change = SecurityChange.objects.all()
        last_security_change = security_change.last()

        assert balance_changes.count() - balance_changes_count_before_update == 0
        assert security_change.count() - security_change_before_update == 0

        assert last_balance_change.change_amount == -buy.total_value
        assert last_security_change.volume_change == buy.volume

        assert last_balance_change.change_amount <= 0
        assert last_security_change.volume_change >= 0
