from datetime import datetime
import pytest
from model_bakery import baker
from actions.models import ActorChoice
from actions.underwrites.models import Underwrite
from securities.models.security import SecurityTypeChoices


@pytest.fixture
def underwrite_security():
    return baker.make(
        'securities.Security',
        name='underwrites-foo',
        symbol='underwrites-bar',
        enigma_id='underwrite_enigma_id',
        industry_code=1,
        security_type=SecurityTypeChoices.STOCK,
    )


@pytest.fixture
def underwrite(single_portfolio, determined_security, underwrite_security):
    underwrite_ = baker.prepare(
        Underwrite,
        datetime=datetime(2024, 5, 1, 12, 0, 0),
        volume=2000,
        inoperative_price=1000,
        total_value=2_000_000,
        security=underwrite_security,
        underlying_asset=determined_security,
        portfolio=single_portfolio,
        uuid='64c4d0f9-0bf8-4632-aecb-5f429407180e',
    )
    underwrite_.set_actor(ActorChoice.MANUAL)
    underwrite_.save()
    return underwrite_
