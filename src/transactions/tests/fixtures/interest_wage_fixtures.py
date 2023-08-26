import datetime
import pytest
from model_bakery import baker

from transactions.models import InterestWage


@pytest.fixture
def interest_wage_transactions(portfolios):
    interest_wage_transactions = []
    for portfolio in portfolios:
        for i in range(5):
            interest_wage_transactions.append(baker.make(
                'transactions.InterestWage',
                transaction_type=InterestWage.InterestWageChoices.MANAGER_WAGE,
                value=2000,
                portfolio=portfolio,
                date=datetime.date(2023, 2, 1 + i),
            ))
        interest_wage_transactions.append(baker.make(
            'transactions.InterestWage',
            transaction_type=InterestWage.InterestWageChoices.MANAGER_WAGE,
            value=10000,
            portfolio=portfolio,
            date=datetime.date(2023, 2, 10),
        ))

    return interest_wage_transactions
