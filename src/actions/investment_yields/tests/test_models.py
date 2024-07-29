import pytest
from rest_framework.exceptions import ValidationError

from actions.investment_yields.models import InvestmentYield
from datetime import datetime
from balance.models import BalanceChange


class TestYieldsModels:
    @pytest.mark.django_db()
    def test_createFund_checlkIfChangesCreatedWithCorrectValues_allOK(
        self, single_portfolio, fund_security
    ):
        yield_ = InvestmentYield.objects.create_manual(
            security=fund_security,
            datetime=datetime.now(),
            total_value=10_000_000,
            portfolio=single_portfolio,
        )
        balance_change = BalanceChange.objects.last()

        assert balance_change.portfolio == yield_.portfolio
        assert balance_change.change_amount == yield_.total_value

    @pytest.mark.django_db()
    def test_createBond_checlkIfChangesCreatedWithCorrectValues_allOK(
        self, single_portfolio, bond_security
    ):
        yield_ = InvestmentYield.objects.create_manual(
            security=bond_security,
            datetime=datetime.now(),
            total_value=10_000_000,
            portfolio=single_portfolio,
        )
        balance_change = BalanceChange.objects.last()

        assert balance_change.portfolio == yield_.portfolio
        assert balance_change.change_amount == yield_.total_value

    @pytest.mark.django_db()
    def test_noInvestmentYieldsExists_tryToCreateAYieldWithWrongType_noInvestmentYieldCreated(
        self, single_portfolio, determined_security
    ):
        with pytest.raises(ValidationError):
            InvestmentYield.objects.create_manual(
                security=determined_security,
                datetime=datetime.now(),
                total_value=10_000_000,
                portfolio=single_portfolio,
            )

        assert BalanceChange.objects.count() == 0
        assert InvestmentYield.objects.count() == 0
