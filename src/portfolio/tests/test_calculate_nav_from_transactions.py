import datetime
import pytest
from model_bakery import baker

from transactions.models import (
    Cash,
    Trade
)


@pytest.fixture
def user():
    user = baker.make('accounts.User')

    return user


@pytest.fixture
def securities():
    securities = []
    for i in range(10):
        security = baker.make('securities.Security', name=f'xxx{str(i)}')
        for j in range(1, 7):
            report_date = datetime.date(2023, 7, j)
            baker.make(
                'securities.MarketDataHistory',
                security=security,
                report_date=report_date,
                close_price=15000,
                last_price=20000,
                high_price=20000,
                low_price=10000,
                open_price=10000
            )
        securities.append(security)

    return securities


@pytest.fixture
def portfolios(user, securities):
    portfolios = []
    for i in range(5):
        portfolios.append(
            baker.make(
                'portfolio.Portfolio',
                name='porfto' + str(i),
                balance=1000000 * (i + 1),
                user=user,
                user_id=user.id,
                units=100 * (i + 1)
            )
        )
        for j in range(5):
            security = securities[j + (i % 2) * 5]
            baker.make(
                'portfolio.PortfolioItem',
                security=security,
                security_id=security.id,
                portfolio=portfolios[-1],
                volume=100,
                is_sold=False
            )

    return portfolios


@pytest.fixture
def cash_transactions(portfolios):
    cash_transactions = []
    for portfolio in portfolios:
        cash_transactions.append(baker.make(
            'transactions.Cash',
            transaction_type=Cash.CashChoices.DEPOSIT,
            nav=10000,
            unit=100,
            portfolio=portfolio,
            created=datetime.date(2023, 1, 1)
        ))
        cash_transactions.append(baker.make(
            'transactions.Cash',
            transaction_type=Cash.CashChoices.WITHDRAW,
            nav=10000,
            unit=50,
            portfolio=portfolio,
            created=datetime.date(2023, 4, 1)
        ))

    return cash_transactions


@pytest.fixture
def trade_transactions(portfolios, securities):
    trade_transactions = []
    for portfolio in portfolios:
        trade_transactions.append(baker.make(
            'transactions.Trade',
            transaction_type=Trade.TradeChoices.BUY,
            security=securities[0],
            security_id=securities[0].id,
            price=10000,
            volume=50,
            portfolio=portfolio,
            created=datetime.date(2023, 2, 1),
        ))
        trade_transactions.append(baker.make(
            'transactions.Trade',
            transaction_type=Trade.TradeChoices.SELL,
            security=securities[0],
            security_id=securities[0].id,
            price=20000,
            volume=25,
            portfolio=portfolio,
            created=datetime.date(2023, 3, 1)
        ))

    return trade_transactions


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
