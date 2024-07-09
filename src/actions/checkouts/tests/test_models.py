import pytest
from django.utils import timezone

from balance.models import BalanceChange
from portfolios.nav_calculator import NAVCalculator
from portfolios.preferences_utils import get_portfolio_preferences
from receivables.models import ReceivableChange
from units.models import UnitsChange


class TestCheckoutAndDepositModel:
    @pytest.mark.django_db()
    def test_portfolioExists_checkoutActionWithDepositCreated_changesCreatedCorrectly(
        self, single_portfolio, checkout_and_deposit
    ):
        receivable_change = ReceivableChange.objects.filter(
            portfolio=single_portfolio
        ).first()
        balance_change = BalanceChange.objects.filter(portfolio=single_portfolio).last()
        assert receivable_change.action == checkout_and_deposit.baseaction_ptr
        assert receivable_change.total_value_change == -1000
        assert receivable_change.datetime == checkout_and_deposit.datetime
        assert balance_change.change_amount == 1000
        assert balance_change.action == checkout_and_deposit.baseaction_ptr
        assert balance_change.datetime == checkout_and_deposit.datetime

    @pytest.mark.django_db()
    def test_portfolioExists_checkoutActionWithDepositCreated_noUnitChangeCreated(
        self, checkout_and_deposit
    ):
        assert not UnitsChange.objects.filter(action=checkout_and_deposit).exists()

    @pytest.mark.django_db()
    def test_checkoutWithDepositExists_checkoutDeleted_respectiveChangesDeletedCorrectly(
        self, single_portfolio, checkout_and_deposit
    ):
        checkout_and_deposit.delete()
        assert BalanceChange.objects.count() == 1
        assert ReceivableChange.objects.count() == 0
        calculator = NAVCalculator(
            {'portfolio': single_portfolio},
            target_date=timezone.now().date(),
            stock_sale_commission_rate=get_portfolio_preferences(
                portfolio=single_portfolio, date=timezone.now().date()
            ).stock_sale_commission_rate,
        )
        calculator.calculate_all()
        assert calculator.value_of_receivables == 0
        assert calculator.balance == 2000
        assert calculator.units == 2


class TestCheckoutAndWithdrawAPI:
    @pytest.mark.django_db()
    def test_checkoutWithoutDepositExists_checkoutDeleted_respectiveChangesDeletedCorrectly(
        self, single_portfolio, checkout_and_withdraw
    ):
        checkout_and_withdraw.delete()
        assert BalanceChange.objects.count() == 1
        assert ReceivableChange.objects.count() == 0
        calculator = NAVCalculator(
            {'portfolio': single_portfolio},
            target_date=timezone.now().date(),
            stock_sale_commission_rate=get_portfolio_preferences(
                portfolio=single_portfolio, date=timezone.now().date()
            ).stock_sale_commission_rate,
        )
        calculator.calculate_all()
        assert calculator.value_of_receivables == 0
        assert calculator.balance == 2000
        assert calculator.units == 2

    @pytest.mark.django_db()
    def test_portfolioExists_checkoutActionWithoutDepositCreated_changesCreatedCorrectly(
        self, single_portfolio, checkout_and_withdraw
    ):
        receivable_change = ReceivableChange.objects.filter(
            portfolio=single_portfolio
        ).first()
        unit_change = UnitsChange.objects.filter(portfolio=single_portfolio).last()
        assert receivable_change.action == checkout_and_withdraw.baseaction_ptr
        assert receivable_change.total_value_change == -1000
        assert receivable_change.datetime == checkout_and_withdraw.datetime
        assert unit_change.volume_change == -1
        assert unit_change.action == checkout_and_withdraw.baseaction_ptr
        assert unit_change.datetime == checkout_and_withdraw.datetime

    @pytest.mark.django_db()
    def test_portfolioExists_checkoutActionWithoutDepositCreated_noBalanceChangeCreated(
        self, checkout_and_withdraw
    ):
        assert not BalanceChange.objects.filter(action=checkout_and_withdraw).exists()
