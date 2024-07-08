import datetime

import pytest

from actions.buys.models import Buy
from actions.option_settlements.models import OptionSettlement
from actions.sales.models import Sale
from securities.models.option_details import OptionTypeChoices


@pytest.fixture
def long_call_settlement(call_security_1100, single_portfolio, determined_security):
    Buy.objects.create_manual(
        security=call_security_1100,
        portfolio=single_portfolio,
        datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
        inoperative_price=100,
        volume=100,
        total_value=100 * 100 * 1000,
    )
    return OptionSettlement.objects.create_manual(
        security=call_security_1100,
        portfolio=single_portfolio,
        underlying_asset=determined_security,
        dismissed_volume=0,
        physical_settlement_volume=50,
        cash_settlement_volume=50,
        strike_price=1100,
        underlying_asset_price=1200,
        option_type=OptionTypeChoices.CALL,
        contract_size=1000,
        datetime=datetime.datetime(2023, 10, 20, 12, 0, 0),
        uuid='5761fbb1-c5ed-4683-a466-4e65e4046f09',
    )


@pytest.fixture
def long_put_settlement(put_security_900, single_portfolio, determined_security):
    Buy.objects.create_manual(
        security=put_security_900,
        portfolio=single_portfolio,
        datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
        inoperative_price=100,
        volume=100,
        total_value=100 * 100 * 1000,
    )
    return OptionSettlement.objects.create_manual(
        security=put_security_900,
        portfolio=single_portfolio,
        underlying_asset=determined_security,
        dismissed_volume=0,
        physical_settlement_volume=50,
        cash_settlement_volume=50,
        strike_price=900,
        underlying_asset_price=700,
        option_type=OptionTypeChoices.PUT,
        contract_size=1000,
        datetime=datetime.datetime(2023, 10, 20, 12, 0, 0),
        uuid='5761fbb1-c5ed-4683-a466-4e65e4046f04',
    )


@pytest.fixture
def short_put_settlement(put_security_900, single_portfolio, determined_security):
    Sale.objects.create_manual(
        security=put_security_900,
        portfolio=single_portfolio,
        datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
        inoperative_price=100,
        volume=100,
        total_value=100 * 100 * 1000,
    )
    return OptionSettlement.objects.create_manual(
        security=put_security_900,
        portfolio=single_portfolio,
        underlying_asset=determined_security,
        dismissed_volume=0,
        physical_settlement_volume=-50,
        cash_settlement_volume=-50,
        strike_price=900,
        underlying_asset_price=700,
        option_type=OptionTypeChoices.PUT,
        contract_size=1000,
        datetime=datetime.datetime(2023, 10, 20, 12, 0, 0),
        uuid='5761fbb1-c5ed-4683-a466-4e65e4046f07',
    )


@pytest.fixture
def short_call_settlement(call_security_1100, single_portfolio, determined_security):
    Sale.objects.create_manual(
        security=call_security_1100,
        portfolio=single_portfolio,
        datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
        inoperative_price=100,
        volume=100,
        total_value=100 * 100 * 1000,
    )
    return OptionSettlement.objects.create_manual(
        security=call_security_1100,
        portfolio=single_portfolio,
        underlying_asset=determined_security,
        dismissed_volume=0,
        physical_settlement_volume=-50,
        cash_settlement_volume=-50,
        strike_price=1100,
        underlying_asset_price=1200,
        option_type=OptionTypeChoices.CALL,
        contract_size=1000,
        datetime=datetime.datetime(2023, 10, 20, 12, 0, 0),
        uuid='5761fbb1-c5ed-4683-a466-4e65e4046f02',
    )
