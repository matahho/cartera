import datetime
import random
import pytest
from model_bakery import baker
from django.core.exceptions import ValidationError

from rest_framework.test import APIClient

from portfolio.models import Portfolio
from transactions.models import Cash

"""
    Cash API test
"""


@pytest.fixture
def user():
    user = baker.make('accounts.User')

    return user


@pytest.fixture
def api_client(user):
    api_client = APIClient()
    api_client.force_authenticate(user=user)

    return api_client


@pytest.fixture
def not_permitted_api_client():
    api_client = APIClient()

    return api_client


@pytest.fixture
def portfolio(user):
    portfolio = baker.make(
        'portfolio.Portfolio',
        name='porfto',
        balance=100 * random.random(),
        user=user,
        user_id=user.id,
    )

    return portfolio


@pytest.fixture
def deposit(portfolio):
    deposit = baker.make(
        'transactions.Cash',
        transaction_type=Cash.CashChoices.DEPOSIT,
        date=datetime.date.today(),
        portfolio=portfolio,
        nav=10000,
        unit=100,
    )

    return deposit


@pytest.fixture
def cashes(portfolio):
    deposit = baker.make(
        'transactions.Cash',
        transaction_type=Cash.CashChoices.DEPOSIT,
        date=datetime.date.today(),
        portfolio=portfolio,
        nav=10000,
        unit=100,
    )
    withdraw = baker.make(
        'transactions.Cash',
        transaction_type=Cash.CashChoices.WITHDRAW,
        date=datetime.date.today(),
        portfolio=portfolio,
        nav=10000,
        unit=50,
    )

    return deposit, withdraw


class TestCashAPI:
    path = '/api/v1/transactions/cashes/'

    @pytest.mark.django_db()
    def test_postCash_createDeposit_shouldPass(self, api_client, portfolio):
        unit = random.randint(500, 1000000)
        nav = random.randint(500, 1000000)
        payload = {
            'transaction_type': Cash.CashChoices.DEPOSIT,
            'date': datetime.date.today(),
            'portfolio': portfolio.id,
            'nav': nav,
            'unit': unit,
        }

        old_balance = portfolio.balance
        response = api_client.post(self.path, data=payload)
        new_balance = Portfolio.objects.get(id=portfolio.id).balance

        assert new_balance == old_balance + (nav * unit)
        assert response.status_code == 201

    @pytest.mark.django_db()
    def test_postCash_createWithdrawAfterDepositWithLowerAmount_shouldPass(
        self, api_client, portfolio, deposit
    ):
        unit = deposit.unit - random.randint(0, deposit.unit)
        nav = random.randint(500, 1000000)
        old_balance = portfolio.balance
        payload = {
            'transaction_type': Cash.CashChoices.WITHDRAW,
            'date': datetime.date.today(),
            'portfolio': portfolio.id,
            'nav': nav,
            'unit': unit,
        }
        response = api_client.post(self.path, data=payload)
        new_balance = Portfolio.objects.get(id=portfolio.id).balance

        assert new_balance == old_balance - (nav * unit)
        assert response.status_code == 201

    @pytest.mark.django_db()
    def test_postCash_createWithdrawBeforeDeposit_shouldFail(
        self, api_client, portfolio
    ):
        unit = random.randint(500, 1000000)
        nav = random.randint(500, 1000000)
        payload = {
            'transaction_type': Cash.CashChoices.WITHDRAW,
            'date': datetime.date.today(),
            'portfolio': portfolio.id,
            'nav': nav,
            'unit': unit,
        }
        with pytest.raises(ValidationError):
            api_client.post(self.path, data=payload)

    @pytest.mark.django_db()
    def test_postCash_noAuthentication_shouldFail(
        self, not_permitted_api_client, portfolio
    ):
        unit = random.randint(500, 1000000)
        nav = random.randint(500, 1000000)
        payload = {
            'transaction_type': Cash.CashChoices.DEPOSIT
            if random.randint(1, 10) % 2 == 0
            else Cash.CashChoices.WITHDRAW,
            'date': datetime.date.today(),
            'portfolio': portfolio.id,
            'nav': nav,
            'unit': unit,
        }
        response = not_permitted_api_client.post(self.path, data=payload)

        assert response.status_code == 403

    @pytest.mark.django_db()
    def test_putCash_update_shouldPass(self, api_client, cashes, deposit):
        for cash in cashes:
            unit = int(deposit.unit * random.random())
            nav = random.randint(500, 1000000)
            payload = {
                'transaction_type': cash.transaction_type,
                'date': datetime.date.today(),
                'portfolio': cash.portfolio.id,
                'nav': nav,
                'unit': unit,
            }

            cash.refresh_from_db()
            old_balance = cash.portfolio.balance
            old_amount = cash.amount

            response = api_client.put(f'{self.path}{cash.id}/', data=payload)

            cash.refresh_from_db()
            new_balance = cash.portfolio.balance
            new_amount = cash.amount

            assert response.status_code == 200
            assert new_balance == old_balance - old_amount + new_amount

    @pytest.mark.django_db()
    def test_deleteCash_shouldPass(self, api_client, cashes, deposit):
        for cash in cashes:
            response = api_client.delete(
                f'{self.path}{cash.id}/',
            )
            assert response.status_code == 204

            cash = Cash.objects.filter(id=cash.id).first()
            assert cash is None
