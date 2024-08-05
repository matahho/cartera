import datetime

import pytest

from actions.models import ActionTypeChoice
from receivables.models import Receivable, ReceivableTypeChoice


class TestDPSModel:
    @pytest.mark.django_db()
    def test_portfolioExists_createDPS_receivableChangeAndReceivableCreated(
        self, single_portfolio, determined_security, dps
    ):
        target_datetime = datetime.datetime(
            2023, 1, 1, 12, 0, 0, tzinfo=datetime.timezone.utc
        )
        receivable_obj = Receivable.objects.first()
        assert receivable_obj.amount == 2000 * 100
        assert receivable_obj.type == ReceivableTypeChoice.dps
        assert receivable_obj.portfolio == single_portfolio
        assert receivable_obj.datetime == target_datetime
        assert receivable_obj.security == determined_security
        assert receivable_obj.causal_action == dps.baseaction_ptr

    @pytest.mark.django_db()
    def test_portfolioExists_createDPS_typeSetCorrectly(self, dps):
        assert dps.action_type == ActionTypeChoice.DPS
