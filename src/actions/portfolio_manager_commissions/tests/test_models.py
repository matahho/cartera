import pytest
from django.utils import timezone

from actions.portfolio_manager_commissions.models import PortfolioManagerCommission
from balance.models import BalanceChange


class TestPMCommissionModel:
    @pytest.mark.django_db()
    def test_portfolioExists_PMCommissionModelCreated_balanceChangedCreated(
        self, single_portfolio
    ):
        commission_action = PortfolioManagerCommission.objects.create_manual(
            portfolio=single_portfolio, amount=1000, datetime=timezone.now()
        )
        balance_change = BalanceChange.objects.get(action=commission_action)
        assert balance_change.change_amount == -1000
