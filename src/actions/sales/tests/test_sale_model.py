from datetime import datetime

import pytest
from django.db import IntegrityError
from django_celery_beat.utils import make_aware

from actions.sales.models import Sale
from balance.models import BalanceChange
from securities.models import SecurityChange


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

        assert balance_change.change_amount == sale.total_value
        assert balance_change.change_amount >= 0

        assert security_change.volume_change == -sale.volume
        assert security_change.volume_change <= 0

    @pytest.mark.django_db()
    def test_createSaleForOption_checkIfChangesCreatedWithCorrectValues_allOK(
        self, portfolio_with_change_data, put_security_900
    ):
        sale = Sale.objects.create_manual(
            datetime=datetime.now(),
            inoperative_price=100,
            volume=200,
            total_value=100 * 200,
            security=put_security_900,
            portfolio=portfolio_with_change_data,
        )
        balance_change = BalanceChange.objects.last()
        security_change = SecurityChange.objects.last()

        assert balance_change.change_amount == sale.total_value
        assert balance_change.change_amount >= 0

        assert security_change.volume_change == -sale.volume
        assert security_change.volume_change <= 0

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

    @pytest.mark.django_db()
    def test_saleExistsWithACSDTransactionID_tryToCreateSaleWithSameCSDTransactionIDOnSamePortfolio_constraintError(
        self,
        sale,
        determined_security,
    ):
        sale.csd_transaction_id = 'IR123'
        sale.save()
        sale.refresh_from_db()
        assert sale.csd_transaction_id == 'IR123'

        with pytest.raises(IntegrityError):
            Sale.objects.create_manual(
                portfolio=sale.portfolio,
                security=determined_security,
                datetime=make_aware(datetime(2023, 1, 4, 12, 0, 0)),
                volume=10,
                inoperative_price=90,
                total_value=10 * 90,
                uuid='3335844b-d08c-4935-b6c2-ebc3f82f4b04',
                csd_transaction_id='IR123',
            ),
        assert Sale.objects.count() == 1
