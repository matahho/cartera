import pytest
from rest_framework import status
from rest_framework.reverse import reverse
from actions.models import BaseAction, ActionTypeChoice
from securities.models.security import SecurityTypeChoices


class TestAllPortfolioManagerActionsAPI:
    @pytest.mark.django_db()
    def test_portfolioManagerWithAllActionsExists_listAPICalled_correctResponseReturned(
        self,
        snapshot,
        api_client_with_auth_header,
        all_portfolio_manager_actions,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'accounts:actions-list',
            )
            + '?descending=false'
        )
        expected_number_of_actions = len(BaseAction.__subclasses__())
        assert len(response.json()['results']) == expected_number_of_actions
        snapshot.assert_match(response.json())

    @pytest.mark.django_db()
    def test_portfolioManagerWithAllActionsExists_listAPICalledWithActionTypeFilter_correctResponseReturned(
        self,
        snapshot,
        api_client_with_auth_header,
        all_portfolio_manager_actions,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'accounts:actions-list',
            )
            + '?action_type=withdrawal&descending=false',
        )
        assert len(response.json()['results']) == 1
        snapshot.assert_match(response.json())

    @pytest.mark.django_db()
    def test_portfolioManagerWithAllActionsExists_listAPICalledWithWrongActionTypeFilter_correctResponseReturned(
        self,
        snapshot,
        api_client_with_auth_header,
        all_portfolio_manager_actions,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'accounts:actions-list',
            )
            + '?action_type=bullshit&descending=false',
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioManagerWithAllActionsExists_listAPICalledWithSecurityFilter_correctResponseReturned(
        self,
        snapshot,
        api_client_with_auth_header,
        all_portfolio_manager_actions,
        determined_security,
        fund_security,
        underwrite_security,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'accounts:actions-list',
            )
            + f'?security_id={determined_security.enigma_id}&descending=false',
        )

        assert len(response.json()['results']) == 12

        snapshot.assert_match(response.content)

        response_for_fund = api_client_with_auth_header.get(
            reverse(
                'accounts:actions-list',
            )
            + f'?security_id={fund_security.enigma_id}&descending=false',
        )
        assert len(response_for_fund.json()['results']) == 1
        snapshot.assert_match(response_for_fund.content)

        response_for_underwrite = api_client_with_auth_header.get(
            reverse(
                'accounts:actions-list',
            )
            + f'?security_id={underwrite_security.enigma_id}',
        )
        assert len(response_for_underwrite.json()['results']) == 1
        snapshot.assert_match(response_for_underwrite.content)

    @pytest.mark.django_db()
    def test_portfolioManagerWithAllActionsExists_listAPICalledWithAnotherSecurityFilter_correctResponseReturned(
        self,
        snapshot,
        api_client_with_auth_header,
        all_portfolio_manager_actions,
        industry_one_security,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'accounts:actions-list',
            )
            + f'?security_id={industry_one_security.enigma_id}&descending=false',
        )
        assert len(response.json()['results']) == 5
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioManagerWithAllActionsExists_listAPIWithFilterCalled_allActionsAreFilteredCorrectly(
        self, snapshot, api_client_with_auth_header, all_portfolio_manager_actions
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'accounts:actions-list',
            )
            + '?descending=false'
        )
        expected_number_of_actions = len(BaseAction.__subclasses__())
        assert len(response.json()['results']) == expected_number_of_actions
        snapshot.assert_match(response.json())
        for action_type in ActionTypeChoice.choices:
            response = api_client_with_auth_header.get(
                reverse(
                    'accounts:actions-list',
                )
                + f'?action_type={action_type[0]}&descending=false',
            )
            assert len(response.json()['results']) == 1

    @pytest.mark.django_db()
    def test_portfolioManagerWithAllActionsExists_listAPIWithMultipleFilterCalled_allActionsAreFilteredCorrectly(
        self, snapshot, api_client_with_auth_header, all_portfolio_manager_actions
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'accounts:actions-list',
            )
            + '?descending=false'
        )
        expected_number_of_actions = len(BaseAction.__subclasses__())
        assert len(response.json()['results']) == expected_number_of_actions
        snapshot.assert_match(response.json())
        q_param = ''
        for action_type in ActionTypeChoice.choices:
            if action_type[0] == 'dps':
                continue
            q_param += f'&action_type={action_type[0]}'
        q_param = q_param[1:]

        response = api_client_with_auth_header.get(
            reverse(
                'accounts:actions-list',
            )
            + f'?{q_param}&descending=false'
        )

        assert len(response.json()['results']) == len(ActionTypeChoice.choices) - 1

    @pytest.mark.django_db()
    def test_portfolioManagerWithAllActionsExists_listAPICalledWithSecurityTypeFilter_correctResponseReturned(
        self,
        snapshot,
        api_client_with_auth_header,
        all_portfolio_manager_actions,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'accounts:actions-list',
            )
            + f'?security_type={SecurityTypeChoices.FUND}&descending=false',
        )

        assert len(response.json()['results']) == 1

        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_allActionsExistForPM_listAPICalledWithDescendingOrderBasedOnDatetime_orderedBasedOnDatetimeAndCreated(
        self, snapshot, api_client_with_auth_header, all_portfolio_manager_actions
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'accounts:actions-list',
            )
            + '?descending=true'
        )
        snapshot.assert_match(response.content)
