import datetime

import pytest

from actions.models import ActionTypeChoice
from receivables.models import Receivable, ReceivableChange, ReceivableTypeChoice


class TestDPSModel:
    @pytest.mark.django_db()
    def test_portfolioExists_createDPS_receivableChangeAndReceivableCreated(
        self, single_portfolio, determined_security, dps
    ):
        target_datetime = datetime.datetime(
            2023, 1, 1, 12, 0, 0, tzinfo=datetime.timezone.utc
        )
        receivable = Receivable.objects.first()
        assert receivable.amount == 2000 * 100
        assert receivable.type == ReceivableTypeChoice.dps
        assert receivable.portfolio == single_portfolio
        assert receivable.datetime == target_datetime
        assert receivable.security == determined_security
        assert receivable.causal_action == dps.baseaction_ptr

        receivable_change = ReceivableChange.objects.first()
        assert receivable_change.total_value_change == 2000 * 100
        assert receivable_change.portfolio == single_portfolio
        assert receivable_change.datetime == target_datetime
        assert receivable_change.action == dps.baseaction_ptr

    @pytest.mark.django_db()
    def test_portfolioExists_createDPS_typeSetCorrectly(self, dps):
        assert dps.action_type == ActionTypeChoice.DPS
