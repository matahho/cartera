import datetime

import pytest
from django.db import IntegrityError
from django.utils import timezone

from actions.capital_raise.exceptions import (
    CapitalRaiseAlreadyExistsError,
    CapitalRaiseRegistrationAlreadyExistsError,
)
from actions.capital_raise.models import CapitalRaise, CapitalRaiseRegistration
from actions.models import ActorChoice
from securities.models import SecurityChange, SecurityAggregation


@pytest.fixture
def portfolio_with_security(single_portfolio, determined_security, dummy_action):
    SecurityChange.objects.create(
        portfolio=single_portfolio,
        datetime=datetime.datetime(2023, 1, 1, 13, 00, 00),
        volume_change=500,
        is_tradable=True,
        security=determined_security,
        action=dummy_action,
    )
    return single_portfolio


class TestCapitalRaiseModel:
    @pytest.mark.django_db()
    def test_userOwnASecurity_sharePremiumCapitalRaiseAppliedToSecurity_portfolioUpdatedAccordingly(
        self,
        determined_security,
        portfolio_with_security,
    ):
        CapitalRaise.objects.create_manual(
            security=determined_security,
            portfolio=portfolio_with_security,
            datetime=datetime.datetime(2023, 1, 1, 14, 00, 00),
            capital_before_raise=10_000_000_000,
            market_cap_before_raise=10_000_000_000,
            share_premium_amount=5_000_000_000,
            owned_shares_count_before_raise=500,
        )
        stock_total = SecurityAggregation.get_total_shares_count_of_a_security(
            security=determined_security,
            filter_kwargs={'portfolio': portfolio_with_security},
        )
        assert stock_total == 750

    @pytest.mark.django_db()
    def test_userOwnASecurity_accumulatedProfitCapitalRaiseAppliedToSecurity_portfolioUpdatedAccordingly(
        self,
        user,
        determined_security,
        portfolio_with_security,
    ):
        CapitalRaise.objects.create_manual(
            security=determined_security,
            portfolio=portfolio_with_security,
            datetime=datetime.datetime(2023, 1, 2, 13, 00, 00),
            capital_before_raise=10_000_000_000,
            market_cap_before_raise=10_000_000_000,
            accumulated_profit_amount=5_000_000_000,
            owned_shares_count_before_raise=500,
        )
        stock_total = SecurityAggregation.get_total_shares_count_of_a_security(
            security=determined_security,
            filter_kwargs={'portfolio': portfolio_with_security},
        )
        assert stock_total == 750

    @pytest.mark.django_db()
    def test_userOwnASecurity_retainedEarningsCapitalRaiseAppliedToSecurity_portfolioUpdatedAccordingly(
        self,
        user,
        determined_security,
        portfolio_with_security,
    ):
        CapitalRaise.objects.create_manual(
            security=determined_security,
            portfolio=portfolio_with_security,
            datetime=datetime.datetime(2023, 1, 2, 13, 00, 00),
            capital_before_raise=10_000_000_000,
            market_cap_before_raise=10_000_000_000,
            retained_earnings_amount=5_000_000_000,
            owned_shares_count_before_raise=500,
        )
        stock_total = SecurityAggregation.get_total_shares_count_of_a_security(
            security=determined_security,
            filter_kwargs={'portfolio': portfolio_with_security},
        )

        assert stock_total == 750

    @pytest.mark.django_db()
    def test_userOwnASecurity_revaluationCapitalRaiseAppliedToSecurity_portfolioUpdatedAccordingly(
        self,
        user,
        determined_security,
        portfolio_with_security,
    ):
        CapitalRaise.objects.create_manual(
            security=determined_security,
            portfolio=portfolio_with_security,
            datetime=datetime.datetime(2023, 1, 2, 13, 00, 00),
            capital_before_raise=10_000_000_000,
            market_cap_before_raise=10_000_000_000,
            revaluation_amount=5_000_000_000,
            owned_shares_count_before_raise=500,
        )
        stock_total = SecurityAggregation.get_total_shares_count_of_a_security(
            security=determined_security,
            filter_kwargs={'portfolio': portfolio_with_security},
        )

        assert stock_total == 750

    @pytest.mark.django_db()
    def test_userOwnASecurity_outsiderEquityCapitalRaiseAppliedToSecurity_portfolioUpdatedAccordingly(
        self,
        user,
        determined_security,
        portfolio_with_security,
        stock_right_security_with_original_security,
    ):
        CapitalRaise.objects.create_manual(
            security=determined_security,
            portfolio=portfolio_with_security,
            datetime=datetime.datetime(2023, 1, 2, 13, 00, 00),
            capital_before_raise=10_000_000_000,
            market_cap_before_raise=10_000_000_000,
            outsiders_equity_amount=5_000_000_000,
            stock_right_security=stock_right_security_with_original_security,
            owned_shares_count_before_raise=500,
        )
        stock_total = SecurityAggregation.get_total_shares_count_of_a_security(
            security=determined_security,
            filter_kwargs={'portfolio': portfolio_with_security},
        )
        stock_right_total = SecurityAggregation.get_total_shares_count_of_a_security(
            security=stock_right_security_with_original_security,
            filter_kwargs={'portfolio': portfolio_with_security},
        )
        assert stock_total == 500
        assert stock_right_total == 250

    @pytest.mark.django_db()
    def test_userOwnASecurity_allPossibleCapitalRaiseAppliedToSecurity_portfolioUpdatedAccordingly(
        self,
        user,
        determined_security,
        portfolio_with_security,
        stock_right_security_with_original_security,
    ):
        CapitalRaise.objects.create_manual(
            security=determined_security,
            portfolio=portfolio_with_security,
            datetime=datetime.datetime(2023, 1, 2, 13, 00, 00),
            capital_before_raise=8_000_000_000,
            market_cap_before_raise=8_000_000_000,
            outsiders_equity_amount=4_000_000_000,
            revaluation_amount=1_000_000_000,
            accumulated_profit_amount=1_000_000_000,
            retained_earnings_amount=1_000_000_000,
            share_premium_amount=1_000_000_000,
            stock_right_security=stock_right_security_with_original_security,
            owned_shares_count_before_raise=500,
        )
        stock_total = SecurityAggregation.get_total_shares_count_of_a_security(
            security=determined_security,
            filter_kwargs={'portfolio': portfolio_with_security},
        )
        stock_right_total = SecurityAggregation.get_total_shares_count_of_a_security(
            security=stock_right_security_with_original_security,
            filter_kwargs={'portfolio': portfolio_with_security},
        )
        assert stock_total == 750
        assert stock_right_total == 250

    @pytest.mark.django_db()
    def test_userDoesNotOwnASecurity_aCapitalRaiseAppliedToSecurity_capitalRaiseHasNoEffect(
        self,
        determined_security,
        single_portfolio,
    ):
        CapitalRaise.objects.create_manual(
            security=determined_security,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 2, 13, 00, 00),
            capital_before_raise=10_000_000_000,
            market_cap_before_raise=10_000_000_000,
            share_premium_amount=5_000_000_000,
            owned_shares_count_before_raise=0,
        )
        stock_total = SecurityAggregation.get_total_shares_count_of_a_security(
            security=determined_security,
            filter_kwargs={'portfolio': single_portfolio},
        )
        assert stock_total == 0

    @pytest.mark.django_db()
    def test_userOwnASecurity_capitalRaiseWithInvalidCapitalBeforeRaiseCreated_errorReturned(
        self, user, determined_security, portfolio_with_security
    ):
        try:
            CapitalRaise.objects.create_manual(
                security=determined_security,
                portfolio=portfolio_with_security,
                datetime=datetime.datetime(2023, 1, 2, 13, 00, 00),
                capital_before_raise=0,
                market_cap_before_raise=120,
                share_premium_amount=5_000_000_000,
                owned_shares_count_before_raise=500,
            )
        except IntegrityError as e:
            assert 'capital_before_raise_not_zero_constraint' in str(e)

    @pytest.mark.django_db()
    def test_userOwnASecurity_capitalRaiseWithInvalidMarketCapBeforeRaiseCreated_errorReturned(
        self,
        user,
        determined_security,
        portfolio_with_security,
    ):
        try:
            CapitalRaise.objects.create_manual(
                security=determined_security,
                portfolio=portfolio_with_security,
                datetime=datetime.datetime(2023, 1, 2, 13, 00, 00),
                capital_before_raise=120,
                market_cap_before_raise=0,
                share_premium_amount=5_000_000_000,
                owned_shares_count_before_raise=500,
            )
        except IntegrityError as e:
            assert 'market_cap_before_raise_not_zero_constraint' in str(e)

    @pytest.mark.django_db()
    def test_userOwnASecurity_capitalRaiseWithInvalidSharePremiumDataCreated_errorReturned(
        self, user, determined_security, portfolio_with_security
    ):
        try:
            CapitalRaise.objects.create_manual(
                security=determined_security,
                portfolio=portfolio_with_security,
                datetime=datetime.datetime(2023, 1, 2, 13, 00, 00),
                capital_before_raise=10_000_000_000,
                market_cap_before_raise=10_000_000_000,
                share_premium_amount=-10,
                owned_shares_count_before_raise=100,
            )
        except IntegrityError as e:
            assert 'positive_capital_raise_constraint' in str(e)

    @pytest.mark.django_db()
    def test_userOwnASecurity_capitalRaiseWithInvalidRetainedEarningsDataCreated_errorReturned(
        self,
        user,
        determined_security,
        portfolio_with_security,
    ):
        try:
            CapitalRaise.objects.create_manual(
                security=determined_security,
                portfolio=portfolio_with_security,
                datetime=datetime.datetime(2023, 1, 2, 13, 00, 00),
                capital_before_raise=10_000_000_000,
                market_cap_before_raise=10_000_000_000,
                retained_earnings_amount=-10,
                owned_shares_count_before_raise=100,
            )
        except IntegrityError as e:
            assert 'positive_capital_raise_constraint' in str(e)

    @pytest.mark.django_db()
    def test_userOwnASecurity_capitalRaiseWithInvalidAccumulatedProfitDataCreated_errorReturned(
        self,
        user,
        determined_security,
        portfolio_with_security,
    ):
        try:
            CapitalRaise.objects.create_manual(
                security=determined_security,
                portfolio=portfolio_with_security,
                datetime=datetime.datetime(2023, 1, 2, 13, 00, 00),
                capital_before_raise=10_000_000_000,
                market_cap_before_raise=10_000_000_000,
                accumulated_profit_amount=-10,
                owned_shares_count_before_raise=100,
            )
        except IntegrityError as e:
            assert 'positive_capital_raise_constraint' in str(e)

    @pytest.mark.django_db()
    def test_userOwnASecurity_capitalRaiseWithInvalidOutsiderEquityDataCreated_errorReturned(
        self,
        user,
        determined_security,
        portfolio_with_security,
        stock_right_security_with_original_security,
    ):
        try:
            CapitalRaise.objects.create_manual(
                security=determined_security,
                portfolio=portfolio_with_security,
                datetime=datetime.datetime(2023, 1, 2, 13, 00, 00),
                capital_before_raise=10_000_000_000,
                market_cap_before_raise=10_000_000_000,
                outsiders_equity_amount=-10,
                stock_right_security=stock_right_security_with_original_security,
                owned_shares_count_before_raise=100,
            )
        except IntegrityError as e:
            assert 'positive_capital_raise_constraint' in str(e)

    @pytest.mark.django_db()
    def test_userOwnASecurity_capitalRaiseWithOusiderEquityAndWithoutStockRightSecurityCreated_errorReturned(
        self,
        user,
        determined_security,
        portfolio_with_security,
    ):
        try:
            CapitalRaise.objects.create_manual(
                security=determined_security,
                portfolio=portfolio_with_security,
                datetime=datetime.datetime(2023, 1, 2, 13, 00, 00),
                capital_before_raise=10_000_000_000,
                market_cap_before_raise=10_000_000_000,
                outsiders_equity_amount=100,
                owned_shares_count_before_raise=100,
            )
        except IntegrityError as e:
            assert 'stock_right_not_none_constraint' in str(e)

    @pytest.mark.django_db()
    def test_capitalRaisedAppliedToPortfolio_capitalRaiseDeleted_changesRevertedAccordingly(
        self,
        user,
        stock_right_security_with_original_security,
        determined_security,
        portfolio_with_security,
    ):
        capital_raise = CapitalRaise.objects.create_manual(
            security=determined_security,
            portfolio=portfolio_with_security,
            datetime=datetime.datetime(2023, 1, 2, 13, 00, 00),
            capital_before_raise=8_000_000_000,
            market_cap_before_raise=8_000_000_000,
            outsiders_equity_amount=4_000_000_000,
            revaluation_amount=1_000_000_000,
            accumulated_profit_amount=1_000_000_000,
            retained_earnings_amount=1_000_000_000,
            share_premium_amount=1_000_000_000,
            stock_right_security=stock_right_security_with_original_security,
            owned_shares_count_before_raise=500,
        )
        stock_total = SecurityAggregation.get_total_shares_count_of_a_security(
            security=determined_security,
            filter_kwargs={'portfolio': portfolio_with_security},
        )
        stock_right_total = SecurityAggregation.get_total_shares_count_of_a_security(
            security=stock_right_security_with_original_security,
            filter_kwargs={'portfolio': portfolio_with_security},
        )

        assert stock_total == 750
        assert stock_right_total == 250

        capital_raise.delete()

        stock_total = SecurityAggregation.get_total_shares_count_of_a_security(
            security=determined_security,
            filter_kwargs={'portfolio': portfolio_with_security},
        )
        stock_right_total = SecurityAggregation.get_total_shares_count_of_a_security(
            security=stock_right_security_with_original_security,
            filter_kwargs={'portfolio': portfolio_with_security},
        )
        assert stock_total == 500
        assert stock_right_total == 0

    @pytest.mark.django_db()
    def test_userOwnASecurity_allPossibleCapitalRaiseAppliedToSecurityWithFractionShare_floorUsedToGiveBonusShare(
        self,
        user,
        stock_right_security_with_original_security,
        determined_security,
        single_portfolio,
        dummy_action,
    ):
        SecurityChange.objects.create(
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 1, 13, 00, 00),
            volume_change=1,
            is_tradable=True,
            security=determined_security,
            action=dummy_action,
        )
        CapitalRaise.objects.create_manual(
            security=determined_security,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 2, 13, 00, 00),
            capital_before_raise=10_000_000_000,
            market_cap_before_raise=10_000_000_000,
            outsiders_equity_amount=15_000_000_000,
            revaluation_amount=3_000_000_000,
            accumulated_profit_amount=3_000_000_000,
            retained_earnings_amount=3_000_000_000,
            share_premium_amount=3_000_000_000,
            stock_right_security=stock_right_security_with_original_security,
            owned_shares_count_before_raise=1,
        )
        stock_total = SecurityAggregation.get_total_shares_count_of_a_security(
            security=determined_security, filter_kwargs={'portfolio': single_portfolio}
        )
        stock_right_total = SecurityAggregation.get_total_shares_count_of_a_security(
            security=stock_right_security_with_original_security,
            filter_kwargs={'portfolio': single_portfolio},
        )
        assert stock_total == 2
        assert stock_right_total == 1

    @pytest.mark.django_db()
    def test_capitalRaiseExists_createAnotherOneWithSameData_errorRaised(
        self,
        single_portfolio,
        determined_security,
        dummy_action,
        capital_raise,
        stock_right_security_with_original_security,
    ):
        with pytest.raises(CapitalRaiseAlreadyExistsError):
            CapitalRaise.objects.create_manual(
                portfolio=single_portfolio,
                security=determined_security,
                stock_right_security=stock_right_security_with_original_security,
                market_cap_before_raise=300_000,
                capital_before_raise=100_000,
                outsiders_equity_amount=50_000,
                retained_earnings_amount=50_000,
                datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
                owned_shares_count_before_raise=500,
            )
        assert CapitalRaise.objects.count() == 1


class TestCapitalRaiseRegistrationModel:
    @pytest.mark.django_db()
    def test_portfolioWithSecurityExists_capitalRaiseRegistrationCreated_sharesBecomeTradable(
        self, portfolio_with_security, determined_security, dummy_action
    ):
        SecurityChange.objects.create(
            portfolio=portfolio_with_security,
            datetime=datetime.datetime(2023, 1, 2, 13, 00, 00),
            volume_change=500,
            is_tradable=False,
            security=determined_security,
            action=dummy_action,
        )
        (
            tradable,
            non_tradable,
        ) = SecurityAggregation.get_tradable_and_non_tradable_of_a_security_for_portfolio_for_a_datetime(
            portfolio_with_security,
            security_id=determined_security.id,
            datetime=timezone.now(),
        )
        assert tradable == 500
        assert non_tradable == 500
        CapitalRaiseRegistration.objects.create_manual(
            portfolio=portfolio_with_security,
            security=determined_security,
            datetime=datetime.datetime(2023, 1, 3, 13, 00, 00),
            registered_bonus_shares_count=500,
        )
        (
            tradable,
            non_tradable,
        ) = SecurityAggregation.get_tradable_and_non_tradable_of_a_security_for_portfolio_for_a_datetime(
            portfolio_with_security,
            security_id=determined_security.id,
            datetime=timezone.now(),
        )
        assert tradable == 1000
        assert non_tradable == 0

    @pytest.mark.django_db()
    def test_CRRegistrationExists_createAnotherOneWithSameData_errorRaised(
        self,
        single_portfolio,
        determined_security,
        dummy_action,
        capital_raise_registration,
    ):
        with pytest.raises(CapitalRaiseRegistrationAlreadyExistsError):
            CapitalRaiseRegistration.objects.create_with_explicit_actor(
                actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
                tracing_number='mznq120a',
                portfolio=single_portfolio,
                security=determined_security,
                datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
                registered_bonus_shares_count=100,
            )
        assert CapitalRaiseRegistration.objects.count() == 1
