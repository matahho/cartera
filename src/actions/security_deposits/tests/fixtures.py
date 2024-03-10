from datetime import datetime

import pytest

from actions.security_deposits.models import SecurityDeposit


@pytest.fixture
def security_deposit(single_portfolio, determined_security):
    return SecurityDeposit.objects.create_manual(
        datetime=datetime.now(),
        deposit_volume=100,
        deposit_price=200,
        total_paid_amount=200 * 100,
        issuance_nav_per_unit=100,
        security=determined_security,
        portfolio=single_portfolio,
        uuid='19a81ad9-3a66-4a30-879d-d2aaa58bd8ff',
    )
