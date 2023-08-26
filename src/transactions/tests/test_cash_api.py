import datetime
import random
import pytest

from django.core.exceptions import ValidationError
from rest_framework.reverse import reverse

from portfolio.models import Portfolio
from transactions.models import Cash
from accounts.tests.fixtures import (
    user,
    api_client,
    not_permitted_api_client
)
from portfolio.tests.fixtures import (
    single_portfolio,
    portfolios
)
from transactions.tests.fixtures import (
    cash_transactions,
    deposit
)

"""
    Cash API test
"""


class TestCashAPI:
    @pytest.mark.django_db()
    def test_postCash_createDeposit_shouldPass(self, api_client, single_portfolio):
        units = random.randint(500, 1000000)
        nav = random.randint(500, 1000000)
        payload = {
            'transaction_type': Cash.CashChoices.DEPOSIT,
            'date': datetime.date.today(),
            'portfolio': single_portfolio.id,
            'nav': nav,
            'units': units,
        }

        old_balance = single_portfolio.balance
        response = api_client.post(reverse('transactions:cashes-list'), data=payload)
        new_balance = Portfolio.objects.get(id=single_portfolio.id).balance

        assert new_balance == old_balance + (nav * units)
        assert response.status_code == 201

    @pytest.mark.django_db()
    def test_postCash_createWithdrawAfterDepositWithLowerAmount_shouldPass(
        self, api_client, single_portfolio, deposit
    ):
        units = deposit.units - random.randint(0, deposit.units)
        nav = random.randint(500, 1000000)
        old_balance = single_portfolio.balance
        payload = {
            'transaction_type': Cash.CashChoices.WITHDRAW,
            'date': datetime.date.today(),
            'portfolio': single_portfolio.id,
            'nav': nav,
            'units': units,
        }
        response = api_client.post(reverse('transactions:cashes-list'), data=payload)
        new_balance = Portfolio.objects.get(id=single_portfolio.id).balance

        assert new_balance == old_balance - (nav * units)
        assert response.status_code == 201

    @pytest.mark.django_db()
    def test_postCash_createWithdrawBeforeDeposit_shouldFail(
        self, api_client, single_portfolio
    ):
        units = random.randint(500, 1000000)
        nav = random.randint(500, 1000000)
        payload = {
            'transaction_type': Cash.CashChoices.WITHDRAW,
            'date': datetime.date.today(),
            'portfolio': single_portfolio.id,
            'nav': nav,
            'units': units,
        }
        with pytest.raises(ValidationError):
            api_client.post(reverse('transactions:cashes-list'), data=payload)

    @pytest.mark.django_db()
    def test_postCash_noAuthentication_shouldFail(
        self, not_permitted_api_client, single_portfolio
    ):
        units = random.randint(500, 1000000)
        nav = random.randint(500, 1000000)
        payload = {
            'transaction_type': Cash.CashChoices.DEPOSIT
            if random.randint(1, 10) % 2 == 0
            else Cash.CashChoices.WITHDRAW,
            'date': datetime.date.today(),
            'portfolio': single_portfolio.id,
            'nav': nav,
            'units': units,
        }
        response = not_permitted_api_client.post(reverse('transactions:cashes-list'), data=payload)

        assert response.status_code == 403

    @pytest.mark.django_db()
    def test_putCash_update_shouldPass(self, api_client, cash_transactions, deposit):
        for cash in cash_transactions:
            units = int(deposit.units * random.random())
            nav = random.randint(500, 1000000)
            payload = {
                'date': datetime.date.today(),
                'nav': nav,
                'units': units,
            }

            cash.refresh_from_db()
            old_balance = cash.portfolio.balance
            old_amount = cash.amount

            response = api_client.put(f'{reverse("transactions:cashes-list")}{cash.id}/', data=payload)

            cash.refresh_from_db()
            new_balance = cash.portfolio.balance
            new_amount = cash.amount

            assert response.status_code == 200
            assert new_balance == old_balance - old_amount + new_amount

    @pytest.mark.django_db()
    def test_deleteCash_shouldPass(self, api_client, cash_transactions, deposit):
        for cash in cash_transactions:
            response = api_client.delete(
                f'{reverse("transactions:cashes-list")}{cash.id}/',
            )
            assert response.status_code == 204

            cash = Cash.objects.filter(id=cash.id).first()
            assert cash is None
