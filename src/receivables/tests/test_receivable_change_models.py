import datetime

import pytest

from receivables.models import ReceivableChange


class TestReceivableChangeModel:
    @pytest.mark.django_db()
    def test_receivableChangeWithPaydayExists_adjustedValueCalled_adjustedValueReturned(
        self, single_portfolio, dummy_action
    ):
        receivable = ReceivableChange.objects.create(
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
            total_value_change=1_000,
            payday=datetime.date(2024, 10, 10),
            action=dummy_action,
        )
        assert (
            receivable.get_adjusted_total_value_change(datetime.date(2023, 10, 11))
            == 791.1392405063291
        )

    @pytest.mark.django_db()
    def test_receivableChangeWithNegativeTotalValueChangeAndPaydayExists_adjustedValueCalled_adjustedValueReturned(
        self, single_portfolio, dummy_action
    ):
        receivable = ReceivableChange.objects.create(
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
            total_value_change=-1_000,
            payday=datetime.date(2024, 10, 10),
            action=dummy_action,
        )
        assert (
            receivable.get_adjusted_total_value_change(datetime.date(2023, 10, 11))
            == -791.1392405063291
        )
