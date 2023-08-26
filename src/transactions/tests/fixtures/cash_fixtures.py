import datetime
import pytest
from model_bakery import baker

from transactions.models import Cash


@pytest.fixture
def cash_transactions(portfolios):
    cash_transactions = []
    for portfolio in portfolios:
        cash_transactions.append(baker.make(
            'transactions.Cash',
            transaction_type=Cash.CashChoices.DEPOSIT,
            nav=10000,
            units=100,
            portfolio=portfolio,
            created=datetime.date(2023, 1, 1)
        ))
        cash_transactions.append(baker.make(
            'transactions.Cash',
            transaction_type=Cash.CashChoices.WITHDRAW,
            nav=10000,
            units=50,
            portfolio=portfolio,
            created=datetime.date(2023, 4, 1)
        ))

    return cash_transactions


@pytest.fixture
def deposit(single_portfolio):
    deposit = baker.make(
        'transactions.Cash',
        transaction_type=Cash.CashChoices.DEPOSIT,
        date=datetime.date.today(),
        portfolio=single_portfolio,
        nav=10000,
        units=100,
    )

    return deposit
