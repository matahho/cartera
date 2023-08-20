import datetime
import pytest
from model_bakery import baker

from transactions.models import Trade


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
