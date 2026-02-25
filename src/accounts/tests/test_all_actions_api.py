import datetime

import pytest
from rest_framework import status
from rest_framework.reverse import reverse

from actions.buys.models import Buy
from actions.models import BaseAction, ActionTypeChoice
from actions.sales.models import Sale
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
        )
        expected_number_of_actions = len(BaseAction.__subclasses__())
        assert response.json()['count'] == expected_number_of_actions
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
            + '?action_type=withdrawal',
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
            + '?action_type=bullshit',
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
            + f'?security_id={determined_security.enigma_id}',
        )

        assert len(response.json()['results']) == 14

        snapshot.assert_match(response.content)

        response_for_fund = api_client_with_auth_header.get(
            reverse(
                'accounts:actions-list',
            )
            + f'?security_id={fund_security.enigma_id}',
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
            + f'?security_id={industry_one_security.enigma_id}',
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
        )
        expected_number_of_actions = len(BaseAction.__subclasses__())
        assert len(response.json()['results']) == expected_number_of_actions
        snapshot.assert_match(response.json())
        for action_type in ActionTypeChoice.choices:
            response = api_client_with_auth_header.get(
                reverse(
                    'accounts:actions-list',
                )
                + f'?action_type={action_type[0]}',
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
            + f'?{q_param}'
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
            + f'?security_type={SecurityTypeChoices.FUND}',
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
        )
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_someTradeExistsWithOtherActions_tryToAggregateThemForPortfolioManager_allReturnedCorrectly(
        self,
        snapshot,
        portfolios,
        api_client_with_auth_header,
        securities,
        all_portfolio_manager_actions,
    ):
        Buy.objects.create_manual(
            portfolio=portfolios[0],
            security=securities[0],
            inoperative_price=100,
            volume=200,
            total_value=100 * 200,
            datetime=datetime.datetime(2025, 1, 10, 12, 0, 0),
        )
        Buy.objects.create_manual(
            portfolio=portfolios[0],
            security=securities[0],
            inoperative_price=100,
            volume=100,
            total_value=100 * 100,
            datetime=datetime.datetime(2025, 1, 10, 12, 0, 0),
        )

        Buy.objects.create_manual(
            portfolio=portfolios[1],
            security=securities[0],
            inoperative_price=100,
            volume=200,
            total_value=100 * 200,
            datetime=datetime.datetime(2025, 1, 10, 12, 0, 0),
        )
        Buy.objects.create_manual(
            portfolio=portfolios[1],
            security=securities[0],
            inoperative_price=100,
            volume=100,
            total_value=100 * 100,
            datetime=datetime.datetime(2025, 1, 10, 12, 0, 0),
        )
        response = api_client_with_auth_header.get(
            reverse(
                'accounts:actions-list',
            ),
            data={'aggregate_trades': 'true'},
        )
        response_json = response.json()
        for item in response_json['results']:
            item.pop('id')
        assert response.json()['count'] == 2 + len(all_portfolio_manager_actions)
        snapshot.assert_match(response_json)

    @pytest.mark.django_db()
    def test_someTradesExistsInDifferentPortfolios_tryToAggregateThem_tradeCommissionsAreAggregatedAsWell(
        self,
        snapshot,
        portfolios,
        api_client_with_auth_header,
        securities,
    ):
        # Section 1
        Buy.objects.create_manual(
            portfolio=portfolios[0],
            security=securities[0],
            inoperative_price=100,
            volume=200,
            total_value=100 * 200,
            datetime=datetime.datetime(2025, 1, 10, 12, 0, 0),
            brokers_commission_amount=1,
            bourse_retail_trades_commission_amount=1,
            central_depository_commission_amount=1,
            IT_management_commission_amount=1,
            bourse_supervision_commission_amount=1,
            rayan_commission_amount=1,
            tax_commission_amount=1,
        )
        Buy.objects.create_manual(
            portfolio=portfolios[0],
            security=securities[0],
            inoperative_price=100,
            volume=100,
            total_value=100 * 100,
            datetime=datetime.datetime(2025, 1, 10, 12, 0, 0),
            brokers_commission_amount=1,
            bourse_retail_trades_commission_amount=1,
            central_depository_commission_amount=1,
            IT_management_commission_amount=1,
            bourse_supervision_commission_amount=1,
            rayan_commission_amount=1,
            tax_commission_amount=1,
        )
        # Section 2
        Buy.objects.create_manual(
            portfolio=portfolios[1],
            security=securities[1],
            inoperative_price=100,
            volume=400,
            total_value=100 * 400,
            datetime=datetime.datetime(2025, 1, 11, 12, 0, 0),
            brokers_commission_amount=1,
            bourse_retail_trades_commission_amount=1,
            central_depository_commission_amount=1,
            IT_management_commission_amount=1,
            bourse_supervision_commission_amount=1,
            rayan_commission_amount=1,
            tax_commission_amount=1,
        )
        Buy.objects.create_manual(
            portfolio=portfolios[1],
            security=securities[1],
            inoperative_price=100,
            volume=200,
            total_value=100 * 200,
            datetime=datetime.datetime(2025, 1, 11, 12, 0, 0),
            brokers_commission_amount=1,
            bourse_retail_trades_commission_amount=1,
            central_depository_commission_amount=1,
            IT_management_commission_amount=1,
            bourse_supervision_commission_amount=1,
            rayan_commission_amount=1,
            tax_commission_amount=1,
        )
        Buy.objects.create_manual(
            portfolio=portfolios[1],
            security=securities[1],
            inoperative_price=100,
            volume=50,
            total_value=100 * 50,
            datetime=datetime.datetime(2025, 1, 11, 12, 0, 0),
            brokers_commission_amount=1,
            bourse_retail_trades_commission_amount=1,
            central_depository_commission_amount=1,
            IT_management_commission_amount=1,
            bourse_supervision_commission_amount=1,
            rayan_commission_amount=1,
            tax_commission_amount=1,
        )
        # Section 3
        Sale.objects.create_manual(
            portfolio=portfolios[2],
            security=securities[1],
            inoperative_price=100,
            volume=400,
            total_value=100 * 400,
            datetime=datetime.datetime(2025, 1, 12, 12, 0, 0),
            brokers_commission_amount=2,
            bourse_retail_trades_commission_amount=2,
            central_depository_commission_amount=2,
            IT_management_commission_amount=2,
            bourse_supervision_commission_amount=2,
            rayan_commission_amount=2,
            tax_commission_amount=2,
        )
        Sale.objects.create_manual(
            portfolio=portfolios[2],
            security=securities[1],
            inoperative_price=100,
            volume=100,
            total_value=100 * 100,
            datetime=datetime.datetime(2025, 1, 12, 12, 0, 0),
            brokers_commission_amount=2,
            bourse_retail_trades_commission_amount=2,
            central_depository_commission_amount=2,
            IT_management_commission_amount=2,
            bourse_supervision_commission_amount=2,
            rayan_commission_amount=2,
            tax_commission_amount=2,
        )

        response = api_client_with_auth_header.get(
            reverse(
                'accounts:actions-list',
            ),
            data={'aggregate_trades': 'true'},
        )

        assert response.data['count'] == 3
        response_json = response.json()
        for item in response_json['results']:
            item.pop('id')
        snapshot.assert_match(response_json)
