import pytest
from rest_framework import status
from rest_framework.reverse import reverse

from actions.models import BaseAction, ActionTypeChoice


class TestAllActionsAPI:
    @pytest.mark.django_db()
    def test_portfolioWithAllActionsExists_listAPICalled_correctResponseReturned(
        self, snapshot, single_portfolio, api_client_with_auth_header, all_actions
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
        )
        expected_number_of_actions = len(BaseAction.__subclasses__())
        assert len(response.json()['results']) == expected_number_of_actions
        snapshot.assert_match(response.json())

    @pytest.mark.django_db()
    def test_portfolioWithAllActionsExists_listAPICalledWithActionTypeFilter_correctResponseReturned(
        self, snapshot, single_portfolio, api_client_with_auth_header, all_actions
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + '?action_type=withdrawal',
        )
        assert len(response.json()['results']) == 1
        snapshot.assert_match(response.json())

    @pytest.mark.django_db()
    def test_portfolioWithAllActionsExists_listAPICalledWithWrongActionTypeFilter_correctResponseReturned(
        self, snapshot, single_portfolio, api_client_with_auth_header, all_actions
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + '?action_type=bullshit',
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioWithAllActionsExists_listAPICalledWithSecurityFilter_correctResponseReturned(
        self,
        snapshot,
        single_portfolio,
        api_client_with_auth_header,
        all_actions,
        determined_security,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + f'?security_id={determined_security.enigma_id}',
        )
        assert len(response.json()['results']) == 7
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioWithAllActionsExists_listAPICalledWithAnotherSecurityFilter_correctResponseReturned(
        self,
        snapshot,
        single_portfolio,
        api_client_with_auth_header,
        all_actions,
        industry_one_security,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + f'?security_id={industry_one_security.enigma_id}',
        )
        assert len(response.json()['results']) == 3
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioWithAllActionsExists_listAPIWithFilterCalled_allActionsAreFilteredCorrectly(
        self, snapshot, single_portfolio, api_client_with_auth_header, all_actions
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
        )
        expected_number_of_actions = len(BaseAction.__subclasses__())
        assert len(response.json()['results']) == expected_number_of_actions
        snapshot.assert_match(response.json())
        for action_type in ActionTypeChoice.choices:
            response = api_client_with_auth_header.get(
                reverse(
                    'portfolios:actions:actions-list',
                    kwargs={'portfolio_uuid': single_portfolio.uuid},
                )
                + f'?action_type={action_type[0]}',
            )
            assert len(response.json()['results']) == 1

    @pytest.mark.django_db()
    def test_portfolioWithAllActionsExists_listAPIWithMultipleFilterCalled_allActionsAreFilteredCorrectly(
        self, snapshot, single_portfolio, api_client_with_auth_header, all_actions
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
        )
        expected_number_of_actions = len(BaseAction.__subclasses__())
        assert len(response.json()['results']) == expected_number_of_actions
        snapshot.assert_match(response.json())

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + f'?action_type={ActionTypeChoice.DPS}&action_type={ActionTypeChoice.BUY}',
        )
        snapshot.assert_match(response.content)
        assert len(response.json()['results']) == 2
