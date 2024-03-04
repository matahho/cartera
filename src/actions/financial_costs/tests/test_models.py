import pytest
from django.utils import timezone

from actions.financial_costs.models import FinancialCost
from balance.models import BalanceChange


class TestFinancialCostModel:
    @pytest.mark.django_db()
    def test_portfolioExists_financialCostModelCreated_balanceChangedCreated(
        self, single_portfolio
    ):
        financial_cost_action = FinancialCost.objects.create_manual(
            portfolio=single_portfolio, amount=1000, datetime=timezone.now()
        )
        balance_change = BalanceChange.objects.get(action=financial_cost_action)
        assert balance_change.change_amount == -1000
