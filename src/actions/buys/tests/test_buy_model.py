from datetime import datetime

import pytest
from django.db import IntegrityError
from django.utils.timezone import make_aware

from actions.buys.models import Buy
from actions.models import ActorChoice
from balance.models import BalanceChange
from securities.models import SecurityChange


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

        assert balance_change.change_amount == -buy.total_value
        assert balance_change.change_amount <= 0

        assert security_change.volume_change == buy.volume
        assert security_change.volume_change >= 0

    @pytest.mark.django_db()
    def test_createBuyForOption_checkIfChangesCreatedWithCorrectValues_allOK(
        self, portfolio_with_change_data, call_security_1100
    ):
        buy = Buy.objects.create_with_explicit_actor(
            actor=ActorChoice.MANUAL,
            datetime=datetime.now(),
            total_value=100 * 200,
            volume=200,
            inoperative_price=100,
            security=call_security_1100,
            portfolio=portfolio_with_change_data,
        )
        balance_change = BalanceChange.objects.last()
        security_change = SecurityChange.objects.last()

        assert balance_change.change_amount == -buy.total_value
        assert balance_change.change_amount <= 0

        assert security_change.volume_change == buy.volume
        assert security_change.volume_change >= 0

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

    @pytest.mark.django_db()
    def test_buyExistsWithACSDTransactionID_tryToCreateBuyWithSameCSDTransactionIDOnSamePortfolio_constraintError(
        self,
        buy,
        determined_security,
    ):
        buy.csd_transaction_id = 'IR123'
        buy.save()
        buy.refresh_from_db()
        assert buy.csd_transaction_id == 'IR123'

        with pytest.raises(IntegrityError):
            Buy.objects.create_manual(
                portfolio=buy.re_portfolio,
                security=determined_security,
                datetime=make_aware(datetime(2023, 1, 4, 12, 0, 0)),
                volume=10,
                inoperative_price=90,
                total_value=10 * 90,
                uuid='10679fab-efc4-4915-8b1b-cab77d8013f2',
                csd_transaction_id='IR123',
            )
        assert Buy.objects.count() == 1
