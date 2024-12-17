import datetime

import pytest

from actions.capital_raise.models import CapitalRaise, CapitalRaiseRegistration
from actions.models import ActorChoice


@pytest.fixture
def capital_raise(
    single_portfolio, determined_security, stock_right_security_with_original_security
):
    return CapitalRaise.objects.create_manual(
        portfolio=single_portfolio,
        security=determined_security,
        stock_right_security=stock_right_security_with_original_security,
        market_cap_before_raise=300_000,
        capital_before_raise=100_000,
        outsiders_equity_amount=50_000,
        retained_earnings_amount=50_000,
        datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        uuid='bd4d6db5-c7e6-469d-a033-578d4445c2fb',
        owned_shares_count_before_raise=2000,
    )


@pytest.fixture
def capital_raise_registration(
    single_portfolio,
    determined_security,
):
    return CapitalRaiseRegistration.objects.create_with_explicit_actor(
        actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
        tracing_number='asdadadad',
        portfolio=single_portfolio,
        security=determined_security,
        datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        uuid='bd4d6db5-c7e6-469d-a033-578d4445c2ab',
        registered_bonus_shares_count=100,
    )
