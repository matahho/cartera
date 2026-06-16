import datetime

import pytest
from django.utils.timezone import make_aware
from model_bakery import baker

from actions.buys.models import Buy
from actions.capital_raise.models import CapitalRaise, CapitalRaiseRegistration
from actions.checkouts.models import CheckoutAndDeposit, CheckoutAndWithdrawal
from actions.cost_amendments.models import CostAmendment
from actions.denied_stock_right_usages.models import DeniedStockRightUsage
from actions.deposits.models import Deposit
from actions.dps.models import DPS
from actions.financial_costs.models import FinancialCost
from actions.income.models import Income
from actions.investment_yields.models import InvestmentYield
from actions.models import ActorChoice
from actions.option_settlements.models import OptionSettlement
from actions.portfolio_manager_commissions.models import PortfolioManagerCommission
from actions.receivable_transfers.models import ReceivableTransfer
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit
from actions.security_withdrawals.models import SecurityWithdrawal
from actions.stock_right_dismissals.models import StockRightDismissal
from actions.stock_right_usages.models import StockRightUsage
from actions.underwrites.models import UnderwriteConversion
from actions.withdrawals.models import Withdrawal
from receivables.models import Receivable
from securities.models.option_details import OptionTypeChoices


@pytest.fixture()
def dummy_action(single_portfolio):
    action = baker.prepare(
        Deposit,
        datetime=make_aware(datetime.datetime(2023, 1, 1, 12, 0, 0)),
        issuance_nav_per_unit=0,
        issued_units=0,
        portfolio=single_portfolio,
    )
    action.set_actor(ActorChoice.MANUAL)
    action.save()
    return action


@pytest.fixture()
def all_actions(
    single_portfolio,
    determined_security,
    industry_one_security,
    put_security_900,
    fund_security,
    underwrite_security,
):
    dps_ = DPS.objects.create_manual(
        portfolio=single_portfolio,
        security=determined_security,
        dividend_per_share=20,
        datetime=make_aware(datetime.datetime(2023, 1, 6, 13, 0, 0)),
        uuid='892dccda-12a5-4e8e-8b16-a7d64a9bf3db',
        share_count=15,
    )
    stock_right_dismissal_ = StockRightDismissal.objects.create_manual(
        portfolio=single_portfolio,
        stock_right_security=industry_one_security,
        dismissed_volume=2,
        datetime=make_aware(datetime.datetime(2023, 1, 9, 14, 0, 0)),
        total_receivable_amount=200,
        uuid='892dccda-18a5-4e8e-8b16-a3d64a9bf3db',
    )

    return [
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            datetime=make_aware(datetime.datetime(2023, 1, 1, 12, 0, 0)),
            issuance_nav_per_unit=100,
            issued_units=100,
            uuid='892dccda-12a5-4e8e-8b16-a3d64a9bf3db',
        ),
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            datetime=make_aware(datetime.datetime(2023, 1, 2, 12, 0, 0)),
            redemption_nav_per_unit=110,
            redeemed_units=10,
            uuid='892dccda-12a5-4e8e-8b16-a3d64a9bf2db',
        ),
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            volume=20,
            inoperative_price=100,
            total_value=20 * 100,
            datetime=make_aware(datetime.datetime(2023, 1, 3, 12, 0, 0)),
            uuid='892dccda-12a5-4e8e-8b16-a1d64a9bf3db',
        ),
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            datetime=make_aware(datetime.datetime(2023, 1, 4, 12, 0, 0)),
            volume=10,
            inoperative_price=90,
            total_value=10 * 90,
            uuid='892dccda-12a5-2e8e-8b16-a3d64a9bf3db',
        ),
        CapitalRaise.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            datetime=make_aware(datetime.datetime(2023, 1, 5, 12, 0, 0)),
            capital_before_raise=100_000,
            market_cap_before_raise=100_000,
            outsiders_equity_amount=50_000,
            share_premium_amount=50_000,
            stock_right_security=industry_one_security,
            uuid='812dccda-12a5-4e8e-8b16-a3d64a9bf3db',
            owned_shares_count_before_raise=10,
        ),
        PortfolioManagerCommission.objects.create_manual(
            portfolio=single_portfolio,
            datetime=make_aware(datetime.datetime(2023, 1, 5, 12, 0, 0)),
            amount=150,
            uuid='852dccda-12a5-4e8e-8b16-a3d64a9bf3db',
        ),
        FinancialCost.objects.create_manual(
            portfolio=single_portfolio,
            datetime=make_aware(datetime.datetime(2023, 1, 5, 13, 0, 0)),
            amount=50,
            uuid='892dccda-12a5-4e8e-8b76-a3d64a9bf3db',
        ),
        CheckoutAndDeposit.objects.create_manual(
            portfolio=single_portfolio,
            receivable=Receivable.objects.get(causal_action=dps_),
            datetime=make_aware(datetime.datetime(2023, 1, 7, 13, 0, 0)),
            uuid='4e1cea33-975a-4335-a1f4-8e50711d4269',
        ),
        CheckoutAndWithdrawal.objects.create_manual(
            portfolio=single_portfolio,
            receivable=Receivable.objects.get(causal_action=stock_right_dismissal_),
            datetime=make_aware(datetime.datetime(2023, 1, 7, 14, 0, 0)),
            redemption_nav_per_unit=100,
            uuid='492dccda-12a5-4e8e-8b16-a3d64a9bf3db',
        ),
        StockRightUsage.objects.create_manual(
            portfolio=single_portfolio,
            stock_right_security=industry_one_security,
            original_security=determined_security,
            used_volume=3,
            datetime=make_aware(datetime.datetime(2023, 1, 8, 14, 0, 0)),
            uuid='292dccda-12a5-4e8e-8b16-a3d64a9bf3db',
        ),
        DeniedStockRightUsage.objects.create_manual(
            portfolio=single_portfolio,
            stock_right_security=industry_one_security,
            original_security=determined_security,
            used_volume=3,
            datetime=make_aware(datetime.datetime(2023, 1, 8, 14, 0, 0)),
            uuid='bbab364a-cec1-48b3-93bb-af7fc276a9f1',
        ),
        SecurityDeposit.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            deposit_price=100,
            deposit_volume=100,
            total_paid_amount=100 * 50,
            issuance_nav_per_unit=100,
            datetime=make_aware(datetime.datetime(2023, 1, 10, 14, 0, 0)),
            uuid='892dccda-18a5-4e8e-8416-a3d64a9bf3db',
        ),
        SecurityWithdrawal.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            withdrawal_price=100,
            withdrawal_volume=50,
            redemption_nav_per_unit=100,
            datetime=make_aware(datetime.datetime(2023, 1, 11, 14, 0, 0)),
            uuid='892dccda-18d5-4e8e-8616-a3d64a9bf3db',
        ),
        CapitalRaiseRegistration.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            datetime=make_aware(datetime.datetime(2023, 1, 6, 12, 0, 0)),
            uuid='812dccda-12a5-4e8e-8b16-a3d64a9bf2db',
            registered_bonus_shares_count=5,
        ),
        InvestmentYield.objects.create_manual(
            portfolio=single_portfolio,
            security=fund_security,
            datetime=make_aware(datetime.datetime(2023, 10, 4, 12, 0, 0)),
            total_value=10_000,
            uuid='1f23ccde-489f-4f6c-be9d-471dd42862c5',
        ),
        OptionSettlement.objects.create_manual(
            portfolio=single_portfolio,
            security=put_security_900,
            underlying_asset=determined_security,
            strike_price=900,
            underlying_asset_price=700,
            cash_settlement_volume=100,
            physical_settlement_volume=200,
            dismissed_volume=30,
            contract_size=1000,
            option_type=OptionTypeChoices.CALL,
            datetime=make_aware(datetime.datetime(2023, 10, 10, 13, 0, 0)),
            uuid='5b2ce62c-8431-4f28-be44-a8174fbf2d18',
            settlement_commission_amount=-1,
            settlement_commission_rate='0.1',
            defaulted_penalty_amount=-2,
            defaulted_penalty_rate='0.2',
        ),
        UnderwriteConversion.objects.create_manual(
            underwrite_security=underwrite_security,
            portfolio=single_portfolio,
            underlying_asset=determined_security,
            datetime=datetime.datetime(2023, 10, 11, 12, 35),
            uuid='073ee46a-0a40-4183-aaee-1527afa2dfc5',
            volume=100,
        ),
        Income.objects.create_manual(
            portfolio=single_portfolio,
            amount=1_000,
            datetime=datetime.datetime(2023, 10, 11, 12, 40),
            uuid='3dd14c27-0cc8-4f91-9505-55f0c88c92cb',
        ),
        ReceivableTransfer.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            total_receivable_amount=2000,
            datetime=make_aware(datetime.datetime(2023, 11, 6, 13, 0, 0)),
            uuid='892dccda-12a5-4e8e-8b16-a7d64a9bf3de',
            total_receivable_volume=10,
        ),
        CostAmendment.objects.create_manual(
            uuid='7e16ab59-ad9d-40d5-86fa-ec6edd4715f6',
            portfolio=single_portfolio,
            security=determined_security,
            change_amount=1_000,
            datetime=make_aware(datetime.datetime(2023, 11, 11, 13, 0, 0)),
        ),
    ]
