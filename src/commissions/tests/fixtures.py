import datetime

import pytest

from actions.models import TradeTypeChoices
from commissions.models import TradeCommission
from securities.models.market_change_log import MarketChoice
from securities.models.security import SecurityTypeChoices


@pytest.fixture
def commissions():
    return [
        TradeCommission.objects.create(
            trade_type=TradeTypeChoices.BUY,
            trade_market=MarketChoice.BOURSE,
            start_date=datetime.date(2019, 1, 1),
            security_type=SecurityTypeChoices.STOCK,
            brokers_rate='0.00304',
            brokers_cap=300_000_000,
            bourse_retail_trades_rate='0.000256',
            bourse_retail_trades_cap=300_000_000,
            central_depository_rate='0.000096',
            central_depository_cap=160_000_000,
            IT_management_rate='0.00008',
            IT_management_cap=80_000_000,
            bourse_supervision_rate='0.00024',
            bourse_supervision_cap=100_000_000,
            tax_rate=0,
        ),
        TradeCommission.objects.create(
            trade_type=TradeTypeChoices.BUY,
            trade_market=MarketChoice.BOURSE,
            start_date=datetime.date(2019, 1, 1),
            security_type=SecurityTypeChoices.STOCK_RIGHT,
            brokers_rate='0.00304',
            brokers_cap=300_000_000,
            bourse_retail_trades_rate='0.000256',
            bourse_retail_trades_cap=300_000_000,
            central_depository_rate='0.000096',
            central_depository_cap=160_000_000,
            IT_management_rate='0.00008',
            IT_management_cap=80_000_000,
            bourse_supervision_rate='0.00024',
            bourse_supervision_cap=100_000_000,
            tax_rate=0,
        ),
        TradeCommission.objects.create(
            trade_type=TradeTypeChoices.SALE,
            trade_market=MarketChoice.BOURSE,
            start_date=datetime.date(2019, 1, 1),
            security_type=SecurityTypeChoices.STOCK,
            brokers_rate='0.00304',
            brokers_cap=300_000_000,
            bourse_retail_trades_rate='0.000256',
            bourse_retail_trades_cap=300_000_000,
            central_depository_rate='0.000144',
            central_depository_cap=240_000_000,
            IT_management_rate='0.00012',
            IT_management_cap=120_000_000,
            bourse_supervision_rate='0.00024',
            bourse_supervision_cap=100_000_000,
            tax_rate='0.005',
        ),
        TradeCommission.objects.create(
            trade_type=TradeTypeChoices.SALE,
            trade_market=MarketChoice.BOURSE,
            start_date=datetime.date(2019, 1, 1),
            security_type=SecurityTypeChoices.STOCK_RIGHT,
            brokers_rate='0.00304',
            brokers_cap=300_000_000,
            bourse_retail_trades_rate='0.000256',
            bourse_retail_trades_cap=300_000_000,
            central_depository_rate='0.000144',
            central_depository_cap=240_000_000,
            IT_management_rate='0.00012',
            IT_management_cap=120_000_000,
            bourse_supervision_rate='0.00024',
            bourse_supervision_cap=100_000_000,
            tax_rate='0.005',
        ),
    ]
