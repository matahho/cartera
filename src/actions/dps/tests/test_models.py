import datetime

import pytest

from actions.dps.exceptions import DPSAlreadyExistsError
from actions.dps.models import DPS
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
        assert receivable_obj.get_amount() == 2000 * 100
        assert receivable_obj.type == ReceivableTypeChoice.dps
        assert receivable_obj.forecasted_payday == dps.payday
        assert receivable_obj.portfolio == single_portfolio
        assert receivable_obj.datetime == target_datetime
        assert receivable_obj.security == determined_security
        assert receivable_obj.causal_action == dps.baseaction_ptr

    @pytest.mark.django_db()
    def test_portfolioExists_createDPSWithPayday_receivableChangeAndReceivableCreatedWithCorrectPayday(
        self, single_portfolio, determined_security, dps_with_payday
    ):
        target_datetime = datetime.datetime(
            2023, 1, 1, 12, 0, 0, tzinfo=datetime.timezone.utc
        )
        receivable_obj = Receivable.objects.first()
        assert receivable_obj.get_amount() == 2000 * 100
        assert receivable_obj.type == ReceivableTypeChoice.dps
        assert receivable_obj.forecasted_payday == datetime.date(2024, 1, 1)
        assert receivable_obj.portfolio == single_portfolio
        assert receivable_obj.datetime == target_datetime
        assert receivable_obj.security == determined_security
        assert receivable_obj.causal_action == dps_with_payday.baseaction_ptr

    @pytest.mark.django_db()
    def test_portfolioExists_createDPS_typeSetCorrectly(self, dps):
        assert dps.action_type == ActionTypeChoice.DPS

    @pytest.mark.django_db()
    def test_dpsAndItsReceivableExists_modifyDPS_receivableIsUpdatedAccordingly(
        self, dps
    ):
        assert Receivable.objects.count() == 1
        rec = Receivable.objects.first()
        assert rec.datetime.date() == dps.datetime.date()
        assert rec.get_amount() == dps.get_total_amount()
        assert rec.forecasted_payday == dps.payday

        dps.payday = datetime.datetime(2023, 11, 25, 12, 0, 0)
        dps.datetime = datetime.datetime(2023, 11, 1, 12, 0, 0)
        dps.save()

        assert Receivable.objects.count() == 1
        rec = Receivable.objects.first()
        assert rec.datetime.date() == datetime.datetime(2023, 11, 1, 12, 0, 0).date()
        assert rec.forecasted_payday == datetime.datetime(2023, 11, 25, 12, 0, 0).date()

    @pytest.mark.django_db()
    def test_dpsAlreadyExists_createNewDPSOnSameDayPortfolioAndSecurity_uniqueConstraintErrorRaise(
        self, dps, determined_security, single_portfolio
    ):
        with pytest.raises(DPSAlreadyExistsError):
            DPS.objects.create_manual(
                portfolio=single_portfolio,
                datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
                dividend_per_share=2000,
                security=determined_security,
                uuid='ef93070f-b1dc-4f57-9671-e415d7b1c9e2',
            )
        assert DPS.objects.count() == 1
