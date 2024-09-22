import datetime

import pytest
from django.db import IntegrityError
from django.utils import timezone

from actions.checkouts.models import CheckoutAndWithdrawal, CheckoutAndDeposit
from actions.models import ActorChoice, BaseAction, ActionTypeChoice
from balance.models import BalanceChange
from portfolios.nav_calculator import NAVCalculator
from portfolios.portfolio_analyzer import PortfolioPerformanceAnalyzer
from portfolios.preferences_utils import get_portfolio_preferences
from receivables.api.exceptions import AlreadyCheckedOutError
from receivables.models import Receivable
from securities.models import SecurityChange
from units.models import UnitsChange


class TestCheckoutAndDepositModel:
    @pytest.mark.django_db()
    def test_portfolioExists_checkoutActionWithDepositCreated_changesCreatedCorrectly(
        self, single_portfolio, checkout_and_deposit
    ):
        balance_change = BalanceChange.objects.filter(portfolio=single_portfolio).last()

        assert balance_change.action == checkout_and_deposit.baseaction_ptr
        assert balance_change.datetime == checkout_and_deposit.datetime

    @pytest.mark.django_db()
    def test_portfolioExists_checkoutActionWithDepositCreated_noUnitChangeCreated(
        self, checkout_and_deposit
    ):
        assert not UnitsChange.objects.filter(action=checkout_and_deposit).exists()

    @pytest.mark.django_db()
    def test_checkoutWithDepositExists_checkoutDeleted_respectiveChangesDeletedCorrectly(
        self, single_portfolio, checkout_and_deposit, receivable
    ):
        checkout_and_deposit.delete()
        assert BalanceChange.objects.count() == 1
        _cash_flows = list(
            BaseAction.objects.filter(
                portfolio=single_portfolio,
                action_type__in=[
                    ActionTypeChoice.WITHDRAWAL,
                    ActionTypeChoice.DEPOSIT,
                    ActionTypeChoice.SECURITY_WITHDRAWAL,
                    ActionTypeChoice.SECURITY_DEPOSIT,
                    ActionTypeChoice.CHECKOUT_AND_WITHDRAWAL,
                ],
            ).select_related(
                'withdrawal',
                'deposit',
                'securitywithdrawal',
                'securitydeposit',
                'checkoutandwithdrawal',
                'checkoutandwithdrawal__receivable',
            )
        )
        derivative_actions = list(
            BaseAction.objects.filter(
                portfolio=single_portfolio,
                action_type__in=[
                    ActionTypeChoice.BUY,
                    ActionTypeChoice.SALE,
                    ActionTypeChoice.SECURITY_WITHDRAWAL,
                    ActionTypeChoice.SECURITY_DEPOSIT,
                    ActionTypeChoice.OPTION_SETTLEMENT,
                ],
            ).select_related(
                'buy',
                'sale',
                'securitywithdrawal',
                'securitydeposit',
                'optionsettlement',
            )
        )
        _receivables = Receivable.objects.filter(
            portfolio=single_portfolio,
        ).select_related('checkout_and_deposit', 'checkout_and_withdrawal')
        _stock_security_changes = (
            SecurityChange.objects.filter(
                portfolio=single_portfolio,
            )
            .exclude(PortfolioPerformanceAnalyzer.OPTION_QUERY_FILTER)
            .select_related('security')
        )
        _derivatives_security_changes = SecurityChange.objects.filter(
            PortfolioPerformanceAnalyzer.OPTION_QUERY_FILTER,
            portfolio=single_portfolio,
        ).select_related('security')
        _balance_changes = BalanceChange.objects.filter(
            portfolio=single_portfolio,
        )
        _unit_changes = UnitsChange.objects.filter(
            portfolio=single_portfolio,
        )
        calculator = NAVCalculator(
            {'portfolio': single_portfolio},
            target_date=timezone.now().date(),
            stock_sale_commission_rate=get_portfolio_preferences(
                portfolio=single_portfolio, date=timezone.now().date()
            ).stock_sale_commission_rate,
            stock_change_qs=_stock_security_changes,
            derivative_change_qs=_derivatives_security_changes,
            unit_change_qs=_unit_changes,
            balance_change_qs=_balance_changes,
            receivable_qs=_receivables,
            cash_flow_qs=_cash_flows,
            derivatives_actions=derivative_actions,
        )
        calculator.calculate_all()
        assert calculator.value_of_receivables == receivable.amount
        assert calculator.balance == 2000
        assert calculator.units == 2


class TestCheckoutAndWithdrawalModel:
    @pytest.mark.django_db()
    def test_checkoutWithoutDepositExists_checkoutDeleted_respectiveChangesDeletedCorrectly(
        self, single_portfolio, checkout_and_withdraw, receivable
    ):
        checkout_and_withdraw.delete()
        assert BalanceChange.objects.count() == 1
        _cash_flows = list(
            BaseAction.objects.filter(
                portfolio=single_portfolio,
                action_type__in=[
                    ActionTypeChoice.WITHDRAWAL,
                    ActionTypeChoice.DEPOSIT,
                    ActionTypeChoice.SECURITY_WITHDRAWAL,
                    ActionTypeChoice.SECURITY_DEPOSIT,
                    ActionTypeChoice.CHECKOUT_AND_WITHDRAWAL,
                ],
            ).select_related(
                'withdrawal',
                'deposit',
                'securitywithdrawal',
                'securitydeposit',
                'checkoutandwithdrawal',
                'checkoutandwithdrawal__receivable',
            )
        )
        derivative_actions = list(
            BaseAction.objects.filter(
                portfolio=single_portfolio,
                action_type__in=[
                    ActionTypeChoice.BUY,
                    ActionTypeChoice.SALE,
                    ActionTypeChoice.SECURITY_WITHDRAWAL,
                    ActionTypeChoice.SECURITY_DEPOSIT,
                    ActionTypeChoice.OPTION_SETTLEMENT,
                ],
            ).select_related(
                'buy',
                'sale',
                'securitywithdrawal',
                'securitydeposit',
                'optionsettlement',
            )
        )
        _receivables = Receivable.objects.filter(
            portfolio=single_portfolio,
        ).select_related('checkout_and_deposit', 'checkout_and_withdrawal')
        _stock_security_changes = (
            SecurityChange.objects.filter(
                portfolio=single_portfolio,
            )
            .exclude(PortfolioPerformanceAnalyzer.OPTION_QUERY_FILTER)
            .select_related('security')
        )
        _derivatives_security_changes = SecurityChange.objects.filter(
            PortfolioPerformanceAnalyzer.OPTION_QUERY_FILTER,
            portfolio=single_portfolio,
        ).select_related('security')
        _balance_changes = BalanceChange.objects.filter(
            portfolio=single_portfolio,
        )
        _unit_changes = UnitsChange.objects.filter(
            portfolio=single_portfolio,
        )
        calculator = NAVCalculator(
            {'portfolio': single_portfolio},
            target_date=timezone.now().date(),
            stock_sale_commission_rate=get_portfolio_preferences(
                portfolio=single_portfolio, date=timezone.now().date()
            ).stock_sale_commission_rate,
            stock_change_qs=_stock_security_changes,
            derivative_change_qs=_derivatives_security_changes,
            unit_change_qs=_unit_changes,
            balance_change_qs=_balance_changes,
            receivable_qs=_receivables,
            cash_flow_qs=_cash_flows,
            derivatives_actions=derivative_actions,
        )
        calculator.calculate_all()
        assert calculator.value_of_receivables == receivable.amount
        assert calculator.balance == 2000
        assert calculator.units == 2

    @pytest.mark.django_db()
    def test_portfolioExists_checkoutActionWithoutDepositCreated_changesCreatedCorrectly(
        self, single_portfolio, checkout_and_withdraw
    ):
        unit_change = UnitsChange.objects.filter(portfolio=single_portfolio).last()
        assert unit_change.volume_change == -10
        assert unit_change.action == checkout_and_withdraw.baseaction_ptr
        assert unit_change.datetime == checkout_and_withdraw.datetime

    @pytest.mark.django_db()
    def test_portfolioExists_checkoutActionWithoutDepositCreated_noBalanceChangeCreated(
        self, checkout_and_withdraw
    ):
        assert not BalanceChange.objects.filter(action=checkout_and_withdraw).exists()

    @pytest.mark.django_db()
    def test_receivableAndCheckoutWithdrawalExist_tryToAccessToReceivableCheckoutAction_retrievedCorrectly(
        self, receivable, determined_security, single_portfolio
    ):
        checkout_and_withdrawal = CheckoutAndWithdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=1000,
            datetime=timezone.now(),
            uuid='28628d0d-55e4-4bbc-a156-e93b77a1dc6c',
            receivable=receivable,
        )

        assert receivable.get_checkout_action() == checkout_and_withdrawal
        assert receivable.checkout_datetime == checkout_and_withdrawal.datetime

    @pytest.mark.django_db()
    def test_receivableAndCheckoutDepositExist_tryToAccessToReceivableCheckoutAction_retrievedCorrectly(
        self, receivable, determined_security, single_portfolio
    ):
        checkout_and_deposit_ = CheckoutAndDeposit.objects.create_manual(
            portfolio=single_portfolio,
            datetime=timezone.now(),
            uuid='28628d0d-55e4-4bbc-a156-e93b77a1dc6c',
            receivable=receivable,
        )

        assert receivable.get_checkout_action() == checkout_and_deposit_
        assert receivable.checkout_datetime == checkout_and_deposit_.datetime

    @pytest.mark.django_db()
    def test_receivableWithoutCheckoutExists_tryToAccessToReceivableCheckoutAction_noneReturned(
        self, receivable
    ):
        assert receivable.get_checkout_action() is None
        assert receivable.checkout_datetime is None

    @pytest.mark.django_db()
    def test_receivableCheckoutAndDepositExists_tryToCheckoutWithDepositAgain_notAllowed(
        self, receivable, checkout_and_deposit, single_portfolio
    ):
        assert CheckoutAndDeposit.objects.count() == 1
        with pytest.raises(IntegrityError):
            CheckoutAndDeposit.objects.create_manual(
                portfolio=single_portfolio,
                receivable=receivable,
                datetime=datetime.datetime.now(),
            )
        assert CheckoutAndDeposit.objects.count() == 1
        assert CheckoutAndDeposit.objects.first() == checkout_and_deposit

    @pytest.mark.django_db()
    def test_receivableCheckoutAndWithdrawalExists_tryToCheckoutWithWithdrawalAgain_notAllowed(
        self, receivable, checkout_and_withdraw, single_portfolio
    ):
        assert CheckoutAndWithdrawal.objects.count() == 1

        with pytest.raises(IntegrityError):
            CheckoutAndWithdrawal.objects.create_manual(
                portfolio=single_portfolio,
                receivable=receivable,
                redemption_nav_per_unit=1000,
                datetime=datetime.datetime.now(),
            )

        assert CheckoutAndWithdrawal.objects.count() == 1
        assert CheckoutAndWithdrawal.objects.first() == checkout_and_withdraw

    @pytest.mark.django_db()
    def test_receivableCheckoutAndWithdrawalExists_tryToCheckoutWithDepositAgain_notAllowed(
        self, receivable, checkout_and_withdraw, single_portfolio
    ):
        assert CheckoutAndWithdrawal.objects.count() == 1
        assert CheckoutAndDeposit.objects.count() == 0

        with pytest.raises(AlreadyCheckedOutError):
            CheckoutAndDeposit.objects.create_manual(
                portfolio=single_portfolio,
                receivable=receivable,
                datetime=datetime.datetime.now(),
            )

        assert CheckoutAndWithdrawal.objects.count() == 1
        assert CheckoutAndDeposit.objects.count() == 0

        assert CheckoutAndWithdrawal.objects.first() == checkout_and_withdraw

    @pytest.mark.django_db()
    def test_receivableCheckoutAndDepositExists_tryToCheckiutWithWithdrawalAgain_notAllowed(
        self, receivable, checkout_and_deposit, single_portfolio
    ):
        assert CheckoutAndWithdrawal.objects.count() == 0
        assert CheckoutAndDeposit.objects.count() == 1

        with pytest.raises(AlreadyCheckedOutError):
            CheckoutAndWithdrawal.objects.create_manual(
                portfolio=single_portfolio,
                receivable=receivable,
                datetime=datetime.datetime.now(),
            )

        assert CheckoutAndWithdrawal.objects.count() == 0
        assert CheckoutAndDeposit.objects.count() == 1

        assert CheckoutAndDeposit.objects.first() == checkout_and_deposit

    @pytest.mark.django_db()
    def test_receivableCheckoutExist_TryToEditCheckoutAction_editedCorrectly(
        self, single_portfolio, receivable, checkout_and_deposit
    ):
        assert CheckoutAndDeposit.objects.count() == 1
        c_and_deposit = CheckoutAndDeposit.objects.first()
        c_and_deposit.datetime = datetime.datetime(2024, 12, 15, 0, 0, 0)
        c_and_deposit.set_actor(ActorChoice.MANUAL)
        c_and_deposit.save()
        assert str(c_and_deposit.receivable.id) == str(receivable.id)
        assert c_and_deposit.datetime == datetime.datetime(2024, 12, 15, 0, 0, 0)
        assert receivable.get_checkout_action() == c_and_deposit

    @pytest.mark.django_db()
    def test_noCheckoutAndWithdrawalExists_tryToCreateOneWithZeroRedemptionNavPerUnit_faield(
        self, receivable, single_portfolio
    ):
        with pytest.raises(IntegrityError):
            CheckoutAndWithdrawal.objects.create_manual(
                portfolio=single_portfolio,
                redemption_nav_per_unit=0,
                datetime=timezone.now(),
                receivable=receivable,
            )

        with pytest.raises(IntegrityError):
            CheckoutAndWithdrawal.objects.create_manual(
                portfolio=single_portfolio,
                redemption_nav_per_unit=-10,
                datetime=timezone.now(),
                receivable=receivable,
            )

        assert (
            CheckoutAndWithdrawal.objects.count() == 0
            and CheckoutAndWithdrawal.objects.count() == 0
        )
