import pytest
import datetime
from rest_framework.reverse import reverse

from actions.deposits.models import Deposit
from actions.withdrawals.models import Withdrawal


class TestAggregatedDebtorCreatorAPI:
    @pytest.mark.django_db()
    def test_portfolioWithDepositeExists_debtorCreatorAPICalled_returnCorrectResponse(
        self, snapshot, single_portfolio, api_client_with_auth_header
    ):
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
            issued_units=100,
            issuance_nav_per_unit=100,
            uuid='f9178356-b180-49fe-b271-1a80275d5e36',
        )
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:aggregated-debtor-creditor',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
        )
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioWithWithdrawExists_debtorCreditorAPICalled_returnCorrectResponse(
        self, snapshot, single_portfolio, api_client_with_auth_header
    ):
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=1_232_219,
            redeemed_units=500,
            datetime=datetime.datetime(2023, 2, 28, 12, 0, 0),
        ),
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:aggregated-debtor-creditor',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
        )
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioWithWithdrawAndDepositeActionsExists_debtorCreditorAPICalled_returnCorrectResponse(
        self, snapshot, single_portfolio, api_client_with_auth_header
    ):
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=400,
            redeemed_units=500,
            datetime=datetime.datetime(2023, 2, 28, 12, 0, 0),
        )
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
            issued_units=400,
            issuance_nav_per_unit=500,
            uuid='f9178356-b180-49fe-b271-1a80275d5e36',
        )
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:aggregated-debtor-creditor',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
        )
        snapshot.assert_match(response.content)
