import datetime
import random
import pytest
from model_bakery import baker
from django.core.exceptions import ValidationError

from rest_framework.test import APIClient

from transactions.models import Trade, Cash

"""
    Trade API test
"""


@pytest.fixture
def user():
    user = baker.make('accounts.User')

    return user


@pytest.fixture
def security(user):
    security = baker.make('securities.Security')

    return security


@pytest.fixture
def api_client(user):
    api_client = APIClient()
    api_client.force_authenticate(user=user)

    return api_client


@pytest.fixture
def not_permitted_api_client():
    api_client = APIClient()

    return api_client


@pytest.fixture
def portfolio(user):
    portfolio = baker.make(
        'portfolio.Portfolio',
        name='porfto',
        balance=100 * random.random(),
        user=user,
        user_id=user.id,
    )

    return portfolio


@pytest.fixture
def valid_trades(security, portfolio):
    buys = []
    sells = []
    for i in range(10):
        volume = random.randint(500, 1000000)
        price = random.uniform(500, 1000000)
        buys.append(
            baker.make(
                'transactions.Trade',
                transaction_type=Trade.TradeChoices.BUY,
                date=datetime.date.today(),
                portfolio=portfolio,
                security=security,
                security_id=security.id,
                price=price,
                volume=volume,
            )
        )
        sells.append(
            baker.make(
                'transactions.Trade',
                transaction_type=Trade.TradeChoices.SELL,
                date=datetime.date.today(),
                portfolio=portfolio,
                security=security,
                security_id=security.id,
                price=price * random.random(),
                volume=int(volume * random.random()),
            )
        )
    return buys, sells


@pytest.fixture
def deposit(portfolio):
    baker.make(
        'transactions.Cash',
        transaction_type=Cash.CashChoices.DEPOSIT,
        date=datetime.date.today(),
        portfolio=portfolio,
        nav=10000,
        unit=100,
    )


class TestTradeAPI:
    path = '/api/v1/transactions/trades/'

    @pytest.mark.django_db()
    def test_postTrade_createBuyAfterDeposit_shouldPass(
        self, api_client, security, portfolio, deposit
    ):
        volume = random.randint(500, 1000000)
        price = random.randint(500, 1000000)

        payload = {
            'transaction_type': Trade.TradeChoices.BUY,
            'date': datetime.date.today(),
            'portfolio': portfolio.id,
            'security_id': security.id,
            'price': price,
            'volume': volume,
        }

        old_balance = portfolio.balance

        portfolio_item = portfolio.portfolio_items.not_sold(security=security).first()
        old_volume = 0
        if portfolio_item:
            old_volume = portfolio_item.volume

        response = api_client.post(self.path, data=payload)

        portfolio_item = portfolio.portfolio_items.not_sold(security=security).first()
        new_volume = portfolio_item.volume

        portfolio.refresh_from_db()
        new_balance = portfolio.balance

        assert new_balance == old_balance - (volume * price)
        assert new_volume == old_volume + volume
        assert response.status_code == 201

    @pytest.mark.django_db()
    def test_postTrade_createBuyBeforeDeposit_shouldFail(
        self, api_client, security, portfolio
    ):
        volume = random.randint(500, 1000000)
        price = random.randint(500, 1000000)
        payload = {
            'transaction_type': Trade.TradeChoices.BUY,
            'date': datetime.date.today(),
            'portfolio': portfolio.id,
            'security_id': security.id,
            'price': price,
            'volume': volume,
        }
        response = api_client.post(self.path, data=payload)

        assert response.status_code == 400

    @pytest.mark.django_db()
    def test_postTrade_createSellMoreThanBuy_shouldFail(
        self, api_client, security, portfolio, deposit
    ):
        volume = random.randint(500, 1000000)
        price = random.randint(500, 1000000)
        payload = {
            'transaction_type': Trade.TradeChoices.BUY,
            'date': datetime.date.today(),
            'portfolio': portfolio.id,
            'security_id': security.id,
            'price': price,
            'volume': volume,
            'value': volume * price,
        }
        response = api_client.post(self.path, data=payload)
        assert response.status_code == 201

        volume += random.randint(10, 100)
        payload = {
            'transaction_type': Trade.TradeChoices.SELL,
            'date': datetime.date.today(),
            'portfolio': portfolio.id,
            'security_id': security.id,
            'price': price,
            'volume': volume,
        }

        with pytest.raises(ValidationError):
            api_client.post(self.path, data=payload)

    @pytest.mark.django_db()
    def test_postTrade_noAuthentication_shouldFail(
        self, not_permitted_api_client, security, portfolio
    ):
        volume = random.randint(500, 1000000)
        price = random.randint(500, 1000000)
        payload = {
            'transaction_type': Trade.TradeChoices.BUY
            if random.randint(1, 10) % 2 == 0
            else Trade.TradeChoices.SELL,
            'date': datetime.date.today(),
            'portfolio': portfolio.id,
            'security_id': security.id,
            'price': price,
            'volume': volume,
        }
        response = not_permitted_api_client.post(self.path, data=payload)

        assert response.status_code == 403

    @pytest.mark.django_db()
    def test_putTrade_updateWithPriceVolumeValue_shouldPass(
        self, api_client, deposit, valid_trades
    ):
        # iterate over valid_trades to ensure updating a buy and a sell
        for trades in valid_trades:
            trade = trades[0]
            volume = random.randint(500, 1000000)
            price = random.uniform(500, 1000000)

            payload = {
                'transaction_type': Trade.TradeChoices.BUY,
                'date': datetime.date.today(),
                'portfolio': trade.portfolio.id,
                'security_id': trade.security.id,
                'price': price,
                'volume': volume,
            }

            trade.refresh_from_db()
            portfolio_item = trade.portfolio.portfolio_items.not_sold(
                security=trade.security
            ).first()
            old_item_volume = portfolio_item.volume
            old_balance = trade.portfolio.balance
            old_trade_value = trade.value
            old_trade_volume = trade.volume

            response = api_client.put(f'{self.path}{trade.id}/', data=payload)

            trade.refresh_from_db()
            portfolio_item = trade.portfolio.portfolio_items.not_sold(
                security=trade.security
            ).first()
            new_item_volume = portfolio_item.volume
            new_balance = trade.portfolio.balance
            new_trade_value = trade.value
            new_trade_volume = trade.volume

            assert response.status_code == 200
            assert trade.volume == volume
            assert trade.price == price
            assert (
                new_item_volume == old_item_volume - old_trade_volume + new_trade_volume
            )
            assert new_balance == old_balance + old_trade_value - new_trade_value

    @pytest.mark.django_db()
    def test_deleteTrade_shouldPass(self, api_client, valid_trades):
        trade_id = valid_trades[0][0].id
        response = api_client.delete(
            f'{self.path}{trade_id}/',
        )

        assert response.status_code == 204

        trade = Trade.objects.filter(id=trade_id).first()
        assert trade is None
