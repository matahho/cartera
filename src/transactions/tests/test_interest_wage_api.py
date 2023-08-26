import datetime
import random
import pytest

from rest_framework.reverse import reverse

from transactions.models import InterestWage
from accounts.tests.fixtures import (
    user,
    api_client,
    not_permitted_api_client
)
from portfolio.tests.fixtures import (
    single_portfolio,
    portfolios
)
from transactions.tests.fixtures import interest_wage_transactions

"""
    Interest Wage API test
"""


class TestInterestWageAPI:
    @pytest.mark.django_db()
    def test_postInterestWage_createManagerWage_shouldPass(
            self, api_client, single_portfolio
    ):
        value = random.randint(500, 1000000)

        payload = {
            'transaction_type': InterestWage.InterestWageChoices.MANAGER_WAGE,
            'date': datetime.date.today(),
            'portfolio': single_portfolio.id,
            'value': value,
        }

        old_balance = single_portfolio.balance

        response = api_client.post(reverse('transactions:interest_wage-list'), data=payload)

        single_portfolio.refresh_from_db()
        new_balance = single_portfolio.balance

        assert new_balance == old_balance - value
        assert response.status_code == 201

    @pytest.mark.django_db()
    def test_postInterestWage_noAuthentication_shouldFail(
            self, not_permitted_api_client, single_portfolio
    ):
        value = random.randint(500, 1000000)

        payload = {
            'transaction_type': InterestWage.InterestWageChoices.MANAGER_WAGE,
            'date': datetime.date.today(),
            'portfolio': single_portfolio.id,
            'value': value,
        }

        old_balance = single_portfolio.balance

        response = not_permitted_api_client.post(reverse('transactions:interest_wage-list'), data=payload)

        single_portfolio.refresh_from_db()
        new_balance = single_portfolio.balance

        assert new_balance == old_balance
        assert response.status_code == 403

    @pytest.mark.django_db()
    def test_getAndDeleteInterestWage_deleteSingleInterestWage_shouldPass(
            self, api_client, interest_wage_transactions
    ):
        interest_wage_id = interest_wage_transactions[0].id
        portfolio = interest_wage_transactions[0].portfolio
        old_balance = portfolio.balance

        response_data = api_client.get(reverse('transactions:interest_wage-list') + f'{interest_wage_id}/').data

        value = response_data['value']
        database_value = InterestWage.objects.get(id=interest_wage_id).value

        assert database_value == value

        response = api_client.delete(reverse('transactions:interest_wage-list') + f'{interest_wage_id}/')

        portfolio.refresh_from_db()
        new_balance = portfolio.balance

        assert new_balance == old_balance + value
        assert response.status_code == 204

    @pytest.mark.django_db()
    def test_putInterestWage_updateSingleInterestWage_shouldPass(
            self, api_client, interest_wage_transactions
    ):
        interest_wage = interest_wage_transactions[0]
        old_balance = interest_wage.portfolio.balance
        value = InterestWage.objects.get(id=interest_wage.id).value

        payload = {
            'date': interest_wage.date,
            'value': 1000
        }
        response = api_client.put(reverse('transactions:interest_wage-list') + f'{interest_wage.id}/', data=payload)

        interest_wage.portfolio.refresh_from_db()
        new_balance = interest_wage.portfolio.balance

        assert new_balance == old_balance + value - 1000
        assert response.status_code == 200
