import datetime

import pytest

from actions.underwrites.models import Underwrite
from balance.models import BalanceChange
from securities.models import SecurityChange


class TestUnderwriteModel:
    @pytest.mark.django_db()
    def test_noUnderwriteExists_createNewOne_changesAppliedCorrectly(
        self, determined_security, underwrite_security, single_portfolio
    ):
        assert Underwrite.objects.count() == 0
        assert SecurityChange.objects.count() == 0
        assert BalanceChange.objects.count() == 0

        underwrite_ = Underwrite.objects.create_manual(
            security=underwrite_security,
            portfolio=single_portfolio,
            underlying_asset=determined_security,
            inoperative_price=100,
            volume=20,
            datetime=datetime.datetime(2020, 1, 1, 12, 30),
            total_value=2_000,
        )
        balance_change: BalanceChange = BalanceChange.objects.first()
        security_change: SecurityChange = SecurityChange.objects.first()
        assert Underwrite.objects.count() == 1
        assert balance_change.change_amount == -underwrite_.total_value
        assert security_change.security == determined_security
        assert security_change.volume_change == underwrite_.volume
