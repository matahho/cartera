import datetime

import pytest
from rest_framework.reverse import reverse

from actions.dps.models import DPS
from receivables.models import Receivable


@pytest.fixture
def portfolio_manager_receivables(portfolios, determined_security):
    receivables = []
    for i in range(10):
        dps = DPS.objects.create_manual(
            portfolio=portfolios[i // 5],
            security=determined_security,
            share_count=100 + i,
            dividend_per_share=100 + i,
            datetime=datetime.datetime(2023, 10, 10, 12, 0, 0)
            + datetime.timedelta(seconds=10) * i,
        )
        receivables.append(Receivable.objects.get(causal_action=dps))
    return receivables


class TestPortfolioMangerReceivableAPI:
    receivables_list_url_name = 'accounts:receivables'

    @pytest.mark.django_db()
    def test_portfolioManagerWithReceivablesExists_receivablesListAPICalled_correctResponseReturned(
        self,
        snapshot,
        portfolios,
        receivables,
        portfolio_manager_receivables,
        api_client_with_auth_header,
    ):
        response = api_client_with_auth_header.get(
            reverse(self.receivables_list_url_name)
        )
        response_json = response.json()
        for item in response_json['results']:
            item.pop('id')
        snapshot.assert_match(response_json)
        assert len(response.json()['results']) == 20

    @pytest.mark.django_db()
    def test_portfolioManagerWithSomeCheckedOutReceivablesExists_receivablesListAPICalled_correctResponseReturned(
        self,
        snapshot,
        single_portfolio,
        portfolio_manager_receivables,
        api_client_with_auth_header,
        dummy_action,
    ):
        portfolio_manager_receivables[0].checkout_action = dummy_action
        portfolio_manager_receivables[0].save()
        response = api_client_with_auth_header.get(
            reverse(self.receivables_list_url_name)
        )
        response_json = response.json()
        for item in response_json['results']:
            item.pop('id')
        snapshot.assert_match(response_json)
        assert len(response.json()['results']) == 10

    @pytest.mark.django_db()
    def test_portfolioManagerWithReceivablesExists_receivablesListAPICalledWithNotCheckedOutFilter_okResponseReturned(
        self,
        snapshot,
        single_portfolio,
        receivables,
        api_client_with_auth_header,
        dummy_action,
        portfolio_manager_receivables,
    ):
        receivables[0].checkout_action = dummy_action
        receivables[0].save()
        portfolio_manager_receivables[0].checkout_action = dummy_action
        portfolio_manager_receivables[0].save()
        url = (
            reverse(
                self.receivables_list_url_name,
            )
            + '?not_checked_out=0'
        )
        response = api_client_with_auth_header.get(url)
        response_json = response.json()
        for item in response_json['results']:
            item.pop('id')
        assert len(response.json()['results']) == 2
        snapshot.assert_match(response_json)

    @pytest.mark.django_db()
    def test_portfolioManagerWithReceivablesExists_receivablesListAPICalledWithCheckedOutFilter_correctResponseReturned(
        self,
        snapshot,
        single_portfolio,
        receivables,
        api_client_with_auth_header,
        dummy_action,
        portfolio_manager_receivables,
    ):
        receivables[0].checkout_action = dummy_action
        receivables[0].save()
        portfolio_manager_receivables[0].checkout_action = dummy_action
        portfolio_manager_receivables[0].save()
        url = (
            reverse(
                self.receivables_list_url_name,
            )
            + '?not_checked_out=1'
        )
        response = api_client_with_auth_header.get(url)
        response_json = response.json()
        for item in response_json['results']:
            item.pop('id')
        assert len(response.json()['results']) == 18
        snapshot.assert_match(response_json)

    @pytest.mark.django_db()
    def test_portfolioManagerWithReceivablesExists_receivablesListAPICalledWithDatetimeFilter_correctResponseReturned(
        self,
        snapshot,
        single_portfolio,
        receivables,
        api_client_with_auth_header,
        dummy_dps_action,
        determined_security,
        portfolio_manager_receivables,
    ):
        target_time = datetime.datetime(2020, 1, 1, 2, 0, 0)
        Receivable.objects.create(
            datetime=target_time,
            portfolio=single_portfolio,
            amount=100,
            causal_action=dummy_dps_action,
            security=determined_security,
        )
        url = (
            reverse(
                self.receivables_list_url_name,
            )
            + '?max_date=2020-01-01'
        )
        response = api_client_with_auth_header.get(url)
        response_json = response.json()
        for item in response_json['results']:
            item.pop('id')
        assert len(response.json()['results']) == 1
        snapshot.assert_match(response_json)
