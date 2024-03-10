from datetime import datetime

import pytest

from actions.security_withdrawals.models import SecurityWithdrawal


@pytest.fixture
def security_withdrawal(single_portfolio, determined_security):
    return SecurityWithdrawal.objects.create_manual(
        datetime=datetime.now(),
        withdrawal_volume=100,
        withdrawal_price=200,
        security=determined_security,
        portfolio=single_portfolio,
        redemption_nav_per_unit=100,
        uuid='19a81ad9-3a66-4a30-879d-d2aaa48bd8ff',
    )
