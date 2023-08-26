import datetime
import pytest
from model_bakery import baker

from transactions.models import (
    Trade,
    Cash
)
from transactions.tests.fixtures import (
    cash_transactions,
    trade_transactions
)
from portfolio.tests.fixtures import portfolios
from securities.tests.fixtures import securities
from accounts.tests.fixtures import user

"""
    Unit tests for calculate nav from transactions method in portfolio model
"""


@pytest.fixture
def negative_balance_scenario_additional_transactions(portfolios, securities, trade_transactions, cash_transactions):
    trade_transactions = []
    for portfolio in portfolios:
        trade_transactions.append(baker.make(
            'transactions.Trade',
            transaction_type=Trade.TradeChoices.BUY,
            security=securities[0],
            security_id=securities[0].id,
            price=20000,
            volume=75,
            portfolio=portfolio,
            created=datetime.date(2023, 2, 15),
        ))


@pytest.fixture
def sell_all_securities_scenario_additional_transactions(portfolios, securities, trade_transactions, cash_transactions):
    trade_transactions = []
    for portfolio in portfolios:
        trade_transactions.append(baker.make(
            'transactions.Trade',
            transaction_type=Trade.TradeChoices.SELL,
            security=securities[0],
            security_id=securities[0].id,
            price=20000,
            volume=25,
            portfolio=portfolio,
            created=datetime.date(2023, 2, 15),
        ))


@pytest.fixture
def multiple_sell_buy_deposit_withdraw(portfolios, securities):
    transactions = []
    for i, portfolio in enumerate(portfolios):
        transactions.append(baker.make(
            'transactions.Cash',
            transaction_type=Cash.CashChoices.DEPOSIT,
            nav=10000 * (i + 1),
            units=100,
            portfolio=portfolio,
            date=datetime.date(2023, 1, 1)
        ))
        for j in range(5):
            transactions.append(baker.make(
                'transactions.Trade',
                transaction_type=Trade.TradeChoices.BUY,
                security=securities[j],
                security_id=securities[j].id,
                price=10000 * (i + 1),
                volume=50,
                portfolio=portfolio,
                date=datetime.date(2023, 2, 1),
            ))
            transactions.append(baker.make(
                'transactions.Trade',
                transaction_type=Trade.TradeChoices.SELL,
                security=securities[j],
                security_id=securities[j].id,
                price=4000 * (j + 1) * (i + 1),
                volume=50,
                portfolio=portfolio,
                date=datetime.date(2023, 3, 1)
            ))

        transactions.append(baker.make(
            'transactions.Cash',
            transaction_type=Cash.CashChoices.WITHDRAW,
            nav=15000 * (i + 1),
            units=50,
            portfolio=portfolio,
            date=datetime.date(2023, 4, 1)
        ))

        transactions.append(baker.make(
            'transactions.Trade',
            transaction_type=Trade.TradeChoices.BUY,
            security=securities[0],
            security_id=securities[0].id,
            price=10000,
            volume=50,
            portfolio=portfolio,
            date=datetime.date(2023, 2, 1),
        ))


class TestCalculateNAV:

    @pytest.mark.django_db()
    def test_calculateNAVFromTransactions_onlyCash_shouldPass(self, cash_transactions, portfolios):
        for portfolio in portfolios:
            assert portfolio.calculate_nav_from_transactions() == 10000

    @pytest.mark.django_db()
    def test_calculateNAVFromTransactions_cashAndTrade_shouldPass(
            self,
            trade_transactions,
            cash_transactions,
            portfolios
    ):
        for portfolio in portfolios:
            # In the end we should have 500000 balance and 25 security with 15000 price
            assert portfolio.calculate_nav_from_transactions() == (500000 + (25 * 15000)) / 50

    @pytest.mark.django_db()
    def test_calculateNAVFromTransactions_cashAndTradeNegativeBalance_shouldPass(
            self,
            negative_balance_scenario_additional_transactions,
            portfolios
    ):
        for portfolio in portfolios:
            # In the end we should have -1000000 balance and 100 security with 15000 price
            assert portfolio.calculate_nav_from_transactions() == (-1000000 + (100 * 15000)) / 50

    @pytest.mark.django_db()
    def test_calculateNAVFromTransactions_sellAllTransactions_shouldPass(
            self,
            sell_all_securities_scenario_additional_transactions,
            portfolios
    ):
        for portfolio in portfolios:
            # In the end we should have 1000000 balance
            assert portfolio.calculate_nav_from_transactions() == 20000

    @pytest.mark.django_db()
    def test_calculateNAVFromTransactions_multipleSllBuyTransactions_shouldPass(
            self,
            multiple_sell_buy_deposit_withdraw,
            portfolios
    ):
        for i, portfolio in enumerate(portfolios):
            # In the end we should have 750000 * (i + 1) - 500000 balance and 50 security with 15000 price
            assert portfolio.calculate_nav_from_transactions() == (750000 * (i + 1) - 500000) / 50 + (50 * 15000) / 50
