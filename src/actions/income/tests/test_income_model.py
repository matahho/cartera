from datetime import datetime

import pytest
from django.core.exceptions import ValidationError

from actions.income.models import Income
from actions.models import BaseAction
from balance.models import BalanceChange


class TestIncomeModel:
    @pytest.mark.django_db()
    def test_noIncomeExists_createNewIncome_allChangesCreatedAccordingly(
        self, single_portfolio
    ):
        assert Income.objects.all().count() == 0
        Income.objects.create_manual(
            portfolio=single_portfolio,
            amount=1_000_000,
            datetime=datetime(2020, 1, 1, 12, 15, 0),
        )

        assert BaseAction.objects.count() == 1
        assert BalanceChange.objects.count() == 1
        bc = BalanceChange.objects.first()
        assert bc.change_amount == 1_000_000
        assert bc.portfolio == single_portfolio

    @pytest.mark.django_db()
    def test_noIncomeExists_tryToCreateNewIncomeWithNegativeAmount_failedToCreateAction(
        self, single_portfolio
    ):
        assert Income.objects.all().count() == 0
        with pytest.raises(ValidationError):
            Income.objects.create_manual(
                portfolio=single_portfolio,
                amount=-1_000_000,
                datetime=datetime(2020, 1, 1, 12, 15, 0),
            )

        assert BaseAction.objects.count() == 0
        assert BalanceChange.objects.count() == 0
