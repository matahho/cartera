import datetime
import pytest
from django.db.models import ForeignKey
from rest_framework import status
from rest_framework.reverse import reverse
from actions.buys.models import Buy
from actions.deposits.models import Deposit
from actions.models import BaseAction, ActionTypeChoice, ActorChoice
from actions.sales.models import Sale
from actions.withdrawals.models import Withdrawal
from receivables.models import Receivable
from securities.models import Security
from securities.models.security import SecurityTypeChoices


class TestAllActionsAPI:
    @pytest.mark.django_db()
    def test_portfolioWithAllActionsExists_listAPICalled_correctResponseReturned(
        self,
        snapshot,
        single_portfolio,
        api_client_with_auth_header,
        all_actions,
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
            ),
            data={'action_type': 'withdrawal'},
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
            ),
            data={'action_type': 'bullshit'},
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
        fund_security,
        underwrite_security,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + f'?security_id={determined_security.enigma_id}',
        )

        assert len(response.json()['results']) == 14
        snapshot.assert_match(response.content)

        response_for_fund = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + f'?security_id={fund_security.enigma_id}',
        )
        assert len(response_for_fund.json()['results']) == 1
        snapshot.assert_match(response_for_fund.content)

        response_for_underwrite = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + f'?security_id={underwrite_security.enigma_id}',
        )
        assert len(response_for_underwrite.json()['results']) == 1
        snapshot.assert_match(response_for_underwrite.content)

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
        assert len(response.json()['results']) == 5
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

    @pytest.mark.django_db()
    def test_actionsExistsWithSameDatetime_allActionsAPICalled_remainingBalanceCalculatedCorrectly(
        self, snapshot, single_portfolio, api_client_with_auth_header
    ):
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 1, 13, 0, 0),
            redeemed_units=100,
            redemption_nav_per_unit=100,
            uuid='e6ac7a1e-733b-4d32-8936-dccff8b621e3',
        )
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
            issued_units=100,
            issuance_nav_per_unit=100,
            uuid='f9178356-b180-49fe-b271-1a80275d5e36',
        )
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
        )

        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_actionsExist_checkIfActionsWhichHasSecurityForeignKeyProvidedFilterSetOnSecurity_allFilterSetOK(
        self,
        api_client_with_auth_header,
        all_actions,
        single_portfolio,
        determined_security,
        industry_one_security,
        fund_security,
        bond_security,
    ):
        actions_with_security_fk = set()
        for action in BaseAction.__subclasses__():
            for field in action._meta.get_fields():
                if isinstance(field, ForeignKey) and (
                    field.related_model == Security
                    or field.related_model == Receivable  # For Checkout Actions
                ):
                    actions_with_security_fk.add(action)

        action_ids = set()

        def get_filtered_response(security):
            return [
                action_ids.add(action['id'])
                for action in api_client_with_auth_header.get(
                    reverse(
                        'portfolios:actions:actions-list',
                        kwargs={'portfolio_uuid': single_portfolio.uuid},
                    )
                    + f'?security_id={security.enigma_id}'
                ).json()['results']
            ]

        get_filtered_response(determined_security)
        get_filtered_response(fund_security)
        get_filtered_response(bond_security)
        get_filtered_response(industry_one_security)

        assert len(action_ids) == len(actions_with_security_fk)

    @pytest.mark.django_db()
    def test_portfolioWithAllActionsExists_listAPICalledWithSecurityTypeFilter_correctResponseReturned(
        self,
        snapshot,
        single_portfolio,
        api_client_with_auth_header,
        all_actions,
        determined_security,
        fund_security,
        underwrite_security,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + f'?security_type={SecurityTypeChoices.FUND}&security_type='
            f'{SecurityTypeChoices.OUT_OF_EXCHANGE_STOCK}',
        )

        assert len(response.json()['results']) == 1
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_someTradesExistsWithAllOtherActions_tryToAggregateThem_allAggregatedTradesReturnedCorrectly(
        self,
        snapshot,
        single_portfolio,
        api_client_with_auth_header,
        securities,
        all_actions,
    ):
        # Section 1
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=securities[0],
            inoperative_price=100,
            volume=200,
            total_value=100 * 200,
            datetime=datetime.datetime(2025, 1, 10, 12, 0, 0),
        )
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=securities[0],
            inoperative_price=100,
            volume=100,
            total_value=100 * 100,
            datetime=datetime.datetime(2025, 1, 10, 12, 0, 0),
        )
        # Section 2
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=securities[1],
            inoperative_price=100,
            volume=400,
            total_value=100 * 400,
            datetime=datetime.datetime(2025, 1, 11, 12, 0, 0),
        )
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=securities[1],
            inoperative_price=100,
            volume=200,
            total_value=100 * 200,
            datetime=datetime.datetime(2025, 1, 11, 12, 0, 0),
        )
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=securities[1],
            inoperative_price=100,
            volume=50,
            total_value=100 * 50,
            datetime=datetime.datetime(2025, 1, 11, 12, 0, 0),
        )
        # Section 3
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=securities[1],
            inoperative_price=100,
            volume=400,
            total_value=100 * 400,
            datetime=datetime.datetime(2025, 1, 12, 12, 0, 0),
        )
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=securities[1],
            inoperative_price=100,
            volume=100,
            total_value=100 * 100,
            datetime=datetime.datetime(2025, 1, 12, 12, 0, 0),
        )

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={'aggregate_trades': 'true'},
        )
        assert response.data['count'] == 25
        response_json = response.json()
        for item in response_json['results']:
            item.pop('id')
        snapshot.assert_match(response_json)

    @pytest.mark.django_db()
    def test_someTradeExists_tryToAggregateThem_allAggregatedTradesReturnedCorrectly(
        self,
        snapshot,
        single_portfolio,
        api_client_with_auth_header,
        securities,
    ):
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=securities[0],
            inoperative_price=100,
            volume=200,
            total_value=100 * 200,
            datetime=datetime.datetime(2025, 1, 10, 12, 0, 0),
        )
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=securities[0],
            inoperative_price=100,
            volume=100,
            total_value=100 * 100,
            datetime=datetime.datetime(2025, 1, 10, 12, 0, 0),
        )
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={'aggregate_trades': 'true'},
        )
        assert response.json()['results'][0].get('balance_change') == -30_000
        assert response.json()['results'][0].get('remaining_balance') == -30_000

        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=securities[1],
            inoperative_price=100,
            volume=400,
            total_value=100 * 400,
            datetime=datetime.datetime(2025, 1, 11, 12, 0, 0),
        )
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=securities[1],
            inoperative_price=100,
            volume=200,
            total_value=100 * 200,
            datetime=datetime.datetime(2025, 1, 11, 12, 0, 0),
        )
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=securities[1],
            inoperative_price=100,
            volume=50,
            total_value=100 * 50,
            datetime=datetime.datetime(2025, 1, 11, 12, 0, 0),
        )
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={'aggregate_trades': 'true'},
        )

        assert response.json()['results'][0].get('balance_change') == -65_000
        assert response.json()['results'][0].get('remaining_balance') == -95_000

        Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=securities[1],
            inoperative_price=100,
            volume=400,
            total_value=100 * 400,
            datetime=datetime.datetime(2025, 1, 12, 12, 0, 0),
        )
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=securities[1],
            inoperative_price=100,
            volume=100,
            total_value=100 * 100,
            datetime=datetime.datetime(2025, 1, 12, 12, 0, 0),
        )

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={'aggregate_trades': 'true'},
        )

        assert response.json()['results'][0].get('balance_change') == 50_000
        assert response.json()['results'][0].get('remaining_balance') == -45_000

        assert response.data['count'] == 3
        response_json = response.json()
        for item in response_json['results']:
            item.pop('id')
        snapshot.assert_match(response_json)

    @pytest.mark.django_db()
    def test_someTradeWithDifferenInoperativePricetExists_tryToAggregateThem_weightedAveragePriceCalculateCorrectly(
        self,
        snapshot,
        single_portfolio,
        api_client_with_auth_header,
        securities,
    ):
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=securities[0],
            inoperative_price=100,
            volume=200,
            total_value=100 * 200,
            datetime=datetime.datetime(2025, 1, 10, 12, 0, 0),
        )
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=securities[0],
            inoperative_price=400,
            volume=100,
            total_value=400 * 100,
            datetime=datetime.datetime(2025, 1, 10, 12, 0, 0),
        )
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={'aggregate_trades': 'true'},
        )
        assert response.json()['results'][0].get('balance_change') == -60_000
        assert response.json()['results'][0].get('remaining_balance') == -60_000

        assert (
            response.json()['results'][0].get('details').get('inoperative_price') == 200
        )

        Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=securities[1],
            inoperative_price=200,
            volume=400,
            total_value=200 * 400,
            datetime=datetime.datetime(2025, 1, 12, 12, 0, 0),
        )
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=securities[1],
            inoperative_price=100,
            volume=100,
            total_value=100 * 100,
            datetime=datetime.datetime(2025, 1, 12, 12, 0, 0),
        )

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={'aggregate_trades': 'true'},
        )

        assert response.json()['results'][0].get('balance_change') == 90_000
        assert response.json()['results'][0].get('remaining_balance') == 30_000
        assert (
            response.json()['results'][0].get('details').get('inoperative_price') == 180
        )

        assert response.data['count'] == 2
        response_json = response.json()
        for item in response_json['results']:
            item.pop('id')
        snapshot.assert_match(response_json)

    @pytest.mark.django_db()
    def test_someActionsExists_tryToListThemAllAndAlsoDescendingOrdering_allOrderedBasedOnDatetimeAndCreatedDatetime(
        self, single_portfolio, snapshot, api_client_with_auth_header, all_actions
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
        )
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_someTradesHaveZeroVolume_tryToAggregateThem_shouldHandleDivisionByZeroGracefully(
        self,
        snapshot,
        single_portfolio,
        api_client_with_auth_header,
        securities,
    ):
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=securities[0],
            inoperative_price=100,
            volume=0,
            total_value=100 * 200,
            datetime=datetime.datetime(2025, 1, 10, 12, 0, 0),
        )

        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=securities[0],
            inoperative_price=200,
            volume=0,
            total_value=200 * 200,
            datetime=datetime.datetime(2025, 1, 10, 12, 0, 0),
        )
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=securities[1],
            inoperative_price=100,
            volume=0,
            total_value=100 * 100,
            datetime=datetime.datetime(2025, 1, 12, 12, 0, 0),
        )
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=securities[1],
            inoperative_price=100,
            volume=0,
            total_value=100 * 100,
            datetime=datetime.datetime(2025, 1, 12, 12, 0, 0),
        )

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={'aggregate_trades': 'true'},
        )
        response_json = response.json()
        for item in response_json['results']:
            item.pop('id')
        snapshot.assert_match(response_json)
        assert response.status_code == 200

    @pytest.mark.django_db()
    def test_portfolioWithBuyAndSaleExists_listAPICalled_CommissionDetailsReturnedCorrectly(
        self,
        snapshot,
        single_portfolio,
        api_client_with_auth_header,
        fixed_datetime_buy,
        sale,
    ):
        fixed_datetime_buy.brokers_commission_amount = 10
        fixed_datetime_buy.tax_commission_amount = 20
        fixed_datetime_buy.bourse_retail_trades_rate = '0.0012'
        fixed_datetime_buy.tax_retail_trades_rate = '0.0014'
        fixed_datetime_buy.set_actor(ActorChoice.MANUAL)
        fixed_datetime_buy.save()

        sale.datetime = fixed_datetime_buy.datetime
        sale.rayan_commission_amount = 100
        sale.rayan_rate = '0.002'
        sale.brokers_commission_amount = 200
        sale.brokers_rate = '0.003'
        sale.set_actor(ActorChoice.MANUAL)
        sale.save()

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
        )
        snapshot.assert_match(response.json())

    @pytest.mark.django_db()
    def test_someTradesExists_tryToAggregateThem_tradeCommissionsAreAggregatedAsWell(
        self,
        snapshot,
        single_portfolio,
        api_client_with_auth_header,
        securities,
    ):
        # Section 1
        Buy.objects.create_manual(
            portfolio=single_portfolio,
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
            portfolio=single_portfolio,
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
            portfolio=single_portfolio,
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
            portfolio=single_portfolio,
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
            portfolio=single_portfolio,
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
            portfolio=single_portfolio,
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
            portfolio=single_portfolio,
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
                'portfolios:actions:actions-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={'aggregate_trades': 'true'},
        )

        assert response.data['count'] == 3
        response_json = response.json()
        for item in response_json['results']:
            item.pop('id')
        snapshot.assert_match(response_json)

    @pytest.mark.django_db()
    def test_someTradesWithNegativeCommissions_tryToAggregateThem_commissionBreakdownReturnedAsAbsolute(
        self,
        single_portfolio,
        api_client_with_auth_header,
        securities,
    ):
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=securities[0],
            inoperative_price=100,
            volume=200,
            total_value=100 * 200,
            datetime=datetime.datetime(2025, 1, 10, 12, 0, 0),
            brokers_commission_amount=-10,
            tax_commission_amount=-20,
        )
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=securities[0],
            inoperative_price=100,
            volume=100,
            total_value=100 * 100,
            datetime=datetime.datetime(2025, 1, 10, 12, 0, 0),
            brokers_commission_amount=-5,
            tax_commission_amount=-10,
        )
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=securities[1],
            inoperative_price=100,
            volume=400,
            total_value=100 * 400,
            datetime=datetime.datetime(2025, 1, 12, 12, 0, 0),
            brokers_commission_amount=-7,
            tax_commission_amount=-8,
        )
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=securities[1],
            inoperative_price=100,
            volume=100,
            total_value=100 * 100,
            datetime=datetime.datetime(2025, 1, 12, 12, 0, 0),
            brokers_commission_amount=-3,
            tax_commission_amount=-2,
        )

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={'aggregate_trades': 'true'},
        )

        sale_commissions = response.json()['results'][0]['details']['commissions']
        buy_commissions = response.json()['results'][1]['details']['commissions']
        assert response.status_code == status.HTTP_200_OK
        assert sale_commissions['brokers_commission_amount'] == 10
        assert sale_commissions['tax_commission_amount'] == 10
        assert buy_commissions['brokers_commission_amount'] == 15
        assert buy_commissions['tax_commission_amount'] == 30

    @pytest.mark.django_db()
    def test_tradeActionsWithCashbacksExists_listAPICalled_cashbacksListedCorrectly(
        self, snapshot, single_portfolio, api_client_with_auth_header, buy, sale
    ):
        buy.cashback_amount = 100
        buy.datetime = datetime.datetime(2025, 1, 11, 12, 0, 0)
        buy.save()

        sale.cashback_amount = 200
        sale.datetime = datetime.datetime(2025, 1, 12, 12, 0, 0)
        sale.save()

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
        )

        snapshot.assert_match(response.json())
        assert response.data['count'] == 2

    @pytest.mark.django_db()
    def test_tradeActionsWithCashbacksExists_listAggregatedAPICalled_cashbacksAreAggregated(
        self,
        single_portfolio,
        api_client_with_auth_header,
        securities,
    ):
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=securities[0],
            inoperative_price=100,
            volume=200,
            total_value=100 * 200,
            datetime=datetime.datetime(2025, 1, 11, 12, 0, 0),
            cashback_amount=100,
        )
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=securities[0],
            inoperative_price=100,
            volume=100,
            total_value=100 * 100,
            datetime=datetime.datetime(2025, 1, 11, 12, 0, 0),
            cashback_amount=50,
        )
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=securities[1],
            inoperative_price=100,
            volume=400,
            total_value=100 * 400,
            datetime=datetime.datetime(2025, 1, 12, 12, 0, 0),
            cashback_amount=200,
        )
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=securities[1],
            inoperative_price=100,
            volume=100,
            total_value=100 * 100,
            datetime=datetime.datetime(2025, 1, 12, 12, 0, 0),
            cashback_amount=25,
        )

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={'aggregate_trades': 'true'},
        )

        sale_details = response.json()['results'][0]['details']
        buy_details = response.json()['results'][1]['details']
        assert response.status_code == status.HTTP_200_OK
        assert sale_details['cashback_amount'] == 225
        assert buy_details['cashback_amount'] == 150

    @pytest.mark.django_db()
    def test_sameDayTradesWithDifferentBrokersExist_tryToAggregateThem_tradesAreAggregatedPerBroker(
        self,
        single_portfolio,
        api_client_with_auth_header,
        determined_security,
        brokers,
    ):
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            broker=brokers[0],
            inoperative_price=100,
            volume=200,
            total_value=100 * 200,
            datetime=datetime.datetime(2025, 1, 10, 12, 0, 0),
        )
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            broker=brokers[0],
            inoperative_price=100,
            volume=100,
            total_value=100 * 100,
            datetime=datetime.datetime(2025, 1, 10, 12, 0, 0),
        )
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            broker=brokers[1],
            inoperative_price=100,
            volume=50,
            total_value=100 * 50,
            datetime=datetime.datetime(2025, 1, 10, 12, 0, 0),
        )

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={'aggregate_trades': 'true'},
        )
        trade_details = [item['details'] for item in response.json()['results']]

        assert response.status_code == status.HTTP_200_OK
        assert response.data['count'] == 2
        assert sorted(trade['volume'] for trade in trade_details) == [50, 300]
        assert sorted(trade['total_value'] for trade in trade_details) == [
            5000,
            30000,
        ]
