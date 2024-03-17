from unittest import mock

import pytest
from django.core.exceptions import ValidationError
from django.utils import timezone

from actions.buys.models import Buy
from actions.capital_raise.consumers import (
    create_capital_raise_for_respective_portfolios,
)
from actions.capital_raise.models import CapitalRaise
from actions.models import ActorChoice


@pytest.fixture(autouse=True)
def mocked_security_change_on_commit():
    with mock.patch(
        'securities.models.security_change.transaction.on_commit', new=lambda fn: fn()
    ) as _fixture:
        yield _fixture


class TestCapitalRaiseConsumers:
    def get_mocked_capital_raise_data(self, security):
        return {
            'security_id': security.enigma_id,
            'published_datetime': timezone.now(),
            'tracing_number': '71827398127398',
            'license_id': '71827398127398',
            'capital_before_raise': '300_000',
            'outsiders_equity_amount': '50_000',
            'outsiders_equity_with_stock_right_denial_amount': '50_000',
            'accumulated_profit_amount': '50_000',
            'retained_earnings_amount': '50_000',
            'revaluation_amount': '50_000',
            'share_premium_amount': '50_000',
            'market_cap_before_raise': '600_000',
        }

    @pytest.mark.django_db()
    def test_portfoliosOwningTheSecurityExists_capitalRaiseEventPublished_capitalRaisesCreated(
        self,
        portfolios,
        determined_security,
        stock_right_security_with_original_security,
    ):
        assert not CapitalRaise.objects.exists()
        for item in portfolios:
            Buy.objects.create_manual(
                portfolio=item,
                security=determined_security,
                inoperative_price=100,
                volume=100,
                total_value=100 * 100,
                datetime=timezone.now(),
            )

        create_capital_raise_for_respective_portfolios(
            self.get_mocked_capital_raise_data(determined_security)
        )
        for item in portfolios:
            capital_raise = CapitalRaise.objects.get(portfolio=item)
            assert capital_raise.security == determined_security
            assert capital_raise.actor == ActorChoice.ENIGMA_EVENT_PUBLISHER

    @pytest.mark.django_db()
    def test_portfoliosOwningTheSecurityDoesNotExists_capitalRaiseEventPublished_noCapitalRaiseCreated(
        self,
        portfolios,
        determined_security,
        stock_right_security_with_original_security,
    ):
        assert not CapitalRaise.objects.exists()
        create_capital_raise_for_respective_portfolios(
            self.get_mocked_capital_raise_data(determined_security)
        )
        assert not CapitalRaise.objects.exists()

    @pytest.mark.django_db()
    def test_stockRightSecurityDoesNotExists_capitalRaiseEventPublished_noCapitalRaiseCreated(
        self,
        portfolios,
        determined_security,
    ):
        for item in portfolios:
            Buy.objects.create_manual(
                portfolio=item,
                security=determined_security,
                inoperative_price=100,
                volume=100,
                total_value=100 * 100,
                datetime=timezone.now(),
            )
        assert not CapitalRaise.objects.exists()
        with pytest.raises(ValidationError):
            create_capital_raise_for_respective_portfolios(
                {
                    'security_id': determined_security.enigma_id,
                    'published_datetime': timezone.now(),
                    'tracing_number': '71827398127398',
                    'license_id': '71827398127398',
                    'capital_before_raise': '300_000',
                    'outsiders_equity_amount': '50_000',
                    'outsiders_equity_with_stock_right_denial_amount': '0',
                    'accumulated_profit_amount': '0',
                    'retained_earnings_amount': '0',
                    'revaluation_amount': '0',
                    'share_premium_amount': '0',
                    'market_cap_before_raise': '300_000',
                }
            )
        with pytest.raises(ValidationError):
            create_capital_raise_for_respective_portfolios(
                {
                    'security_id': determined_security.enigma_id,
                    'published_datetime': timezone.now(),
                    'tracing_number': '71827398127398',
                    'license_id': '71827398127398',
                    'capital_before_raise': '300_000',
                    'outsiders_equity_amount': '0',
                    'outsiders_equity_with_stock_right_denial_amount': '50_000',
                    'accumulated_profit_amount': '0',
                    'retained_earnings_amount': '0',
                    'revaluation_amount': '0',
                    'share_premium_amount': '0',
                    'market_cap_before_raise': '300_000',
                }
            )
        assert not CapitalRaise.objects.exists()

    @pytest.mark.django_db()
    def test_stockRightSecurityDoesNotExistsButOutsiderAmountIsZero_capitalRaiseEventPublished_capitalRaiseCreated(
        self,
        portfolios,
        determined_security,
    ):
        for item in portfolios:
            Buy.objects.create_manual(
                portfolio=item,
                security=determined_security,
                inoperative_price=100,
                volume=100,
                total_value=100 * 100,
                datetime=timezone.now(),
            )
        assert not CapitalRaise.objects.exists()
        create_capital_raise_for_respective_portfolios(
            {
                'security_id': determined_security.enigma_id,
                'published_datetime': timezone.now(),
                'tracing_number': '71827398127398',
                'license_id': '71827398127398',
                'capital_before_raise': '300_000',
                'outsiders_equity_amount': '0',
                'outsiders_equity_with_stock_right_denial_amount': '0',
                'accumulated_profit_amount': '0',
                'retained_earnings_amount': '50_000',
                'revaluation_amount': '0',
                'share_premium_amount': '0',
                'market_cap_before_raise': '300_000',
            }
        )

        for item in portfolios:
            capital_raise = CapitalRaise.objects.get(portfolio=item)
            assert capital_raise.security == determined_security
            assert capital_raise.actor == ActorChoice.ENIGMA_EVENT_PUBLISHER

    @pytest.mark.django_db()
    def test_portfoliosOwningTheSecurityExists_capitalRaiseEventWithInvalidDataPublished_errorRaised(
        self,
        portfolios,
        determined_security,
        stock_right_security_with_original_security,
    ):
        for item in portfolios:
            Buy.objects.create_manual(
                portfolio=item,
                security=determined_security,
                inoperative_price=100,
                volume=100,
                total_value=100 * 100,
                datetime=timezone.now(),
            )
        assert not CapitalRaise.objects.exists()
        with pytest.raises(KeyError):
            create_capital_raise_for_respective_portfolios(
                {
                    'published_datetime': timezone.now(),
                    'tracing_number': '71827398127398',
                    'license_id': '71827398127398',
                    'capital_before_raise': '300_000',
                    'outsiders_equity_amount': '50_000',
                    'outsiders_equity_with_stock_right_denial_amount': '50_000',
                    'accumulated_profit_amount': '50_000',
                    'retained_earnings_amount': '50_000',
                    'revaluation_amount': '50_000',
                    'share_premium_amount': '50_000',
                    'market_cap_before_raise': '600_000',
                }
            )
        with pytest.raises(KeyError):
            create_capital_raise_for_respective_portfolios(
                {
                    'security_id': determined_security.enigma_id,
                    'tracing_number': '71827398127398',
                    'license_id': '71827398127398',
                    'capital_before_raise': '300_000',
                    'outsiders_equity_amount': '50_000',
                    'outsiders_equity_with_stock_right_denial_amount': '50_000',
                    'accumulated_profit_amount': '50_000',
                    'retained_earnings_amount': '50_000',
                    'revaluation_amount': '50_000',
                    'share_premium_amount': '50_000',
                    'market_cap_before_raise': '600_000',
                }
            )
        with pytest.raises(KeyError):
            create_capital_raise_for_respective_portfolios(
                {
                    'security_id': determined_security.enigma_id,
                    'published_datetime': timezone.now(),
                    'capital_before_raise': '300_000',
                    'outsiders_equity_amount': '50_000',
                    'outsiders_equity_with_stock_right_denial_amount': '50_000',
                    'accumulated_profit_amount': '50_000',
                    'retained_earnings_amount': '50_000',
                    'revaluation_amount': '50_000',
                    'share_premium_amount': '50_000',
                    'market_cap_before_raise': '600_000',
                }
            )
        with pytest.raises(KeyError):
            create_capital_raise_for_respective_portfolios(
                {
                    'security_id': determined_security.enigma_id,
                    'published_datetime': timezone.now(),
                    'tracing_number': '71827398127398',
                    'license_id': '71827398127398',
                    'outsiders_equity_amount': '50_000',
                    'outsiders_equity_with_stock_right_denial_amount': '50_000',
                    'accumulated_profit_amount': '50_000',
                    'retained_earnings_amount': '50_000',
                    'revaluation_amount': '50_000',
                    'share_premium_amount': '50_000',
                    'market_cap_before_raise': '600_000',
                }
            )
        with pytest.raises(KeyError):
            create_capital_raise_for_respective_portfolios(
                {
                    'security_id': determined_security.enigma_id,
                    'published_datetime': timezone.now(),
                    'tracing_number': '71827398127398',
                    'license_id': '71827398127398',
                    'capital_before_raise': '300_000',
                    'outsiders_equity_with_stock_right_denial_amount': '50_000',
                    'accumulated_profit_amount': '50_000',
                    'retained_earnings_amount': '50_000',
                    'revaluation_amount': '50_000',
                    'share_premium_amount': '50_000',
                    'market_cap_before_raise': '600_000',
                }
            )
        with pytest.raises(KeyError):
            create_capital_raise_for_respective_portfolios(
                {
                    'security_id': determined_security.enigma_id,
                    'published_datetime': timezone.now(),
                    'tracing_number': '71827398127398',
                    'license_id': '71827398127398',
                    'capital_before_raise': '300_000',
                    'outsiders_equity_amount': '50_000',
                    'accumulated_profit_amount': '50_000',
                    'retained_earnings_amount': '50_000',
                    'revaluation_amount': '50_000',
                    'share_premium_amount': '50_000',
                    'market_cap_before_raise': '600_000',
                }
            )
        with pytest.raises(KeyError):
            create_capital_raise_for_respective_portfolios(
                {
                    'security_id': determined_security.enigma_id,
                    'published_datetime': timezone.now(),
                    'tracing_number': '71827398127398',
                    'license_id': '71827398127398',
                    'capital_before_raise': '300_000',
                    'outsiders_equity_amount': '50_000',
                    'outsiders_equity_with_stock_right_denial_amount': '50_000',
                    'retained_earnings_amount': '50_000',
                    'revaluation_amount': '50_000',
                    'share_premium_amount': '50_000',
                    'market_cap_before_raise': '600_000',
                }
            )
        with pytest.raises(KeyError):
            create_capital_raise_for_respective_portfolios(
                {
                    'security_id': determined_security.enigma_id,
                    'published_datetime': timezone.now(),
                    'tracing_number': '71827398127398',
                    'license_id': '71827398127398',
                    'capital_before_raise': '300_000',
                    'outsiders_equity_amount': '50_000',
                    'outsiders_equity_with_stock_right_denial_amount': '50_000',
                    'retained_earnings_amount': '50_000',
                    'revaluation_amount': '50_000',
                    'share_premium_amount': '50_000',
                    'market_cap_before_raise': '600_000',
                }
            )
        with pytest.raises(KeyError):
            create_capital_raise_for_respective_portfolios(
                {
                    'security_id': determined_security.enigma_id,
                    'published_datetime': timezone.now(),
                    'tracing_number': '71827398127398',
                    'license_id': '71827398127398',
                    'capital_before_raise': '300_000',
                    'outsiders_equity_amount': '50_000',
                    'outsiders_equity_with_stock_right_denial_amount': '50_000',
                    'accumulated_profit_amount': '50_000',
                    'revaluation_amount': '50_000',
                    'share_premium_amount': '50_000',
                    'market_cap_before_raise': '600_000',
                }
            )
        with pytest.raises(KeyError):
            create_capital_raise_for_respective_portfolios(
                {
                    'security_id': determined_security.enigma_id,
                    'published_datetime': timezone.now(),
                    'tracing_number': '71827398127398',
                    'license_id': '71827398127398',
                    'capital_before_raise': '300_000',
                    'outsiders_equity_amount': '50_000',
                    'outsiders_equity_with_stock_right_denial_amount': '50_000',
                    'accumulated_profit_amount': '50_000',
                    'retained_earnings_amount': '50_000',
                    'share_premium_amount': '50_000',
                    'market_cap_before_raise': '600_000',
                }
            )
        with pytest.raises(KeyError):
            create_capital_raise_for_respective_portfolios(
                {
                    'security_id': determined_security.enigma_id,
                    'published_datetime': timezone.now(),
                    'tracing_number': '71827398127398',
                    'license_id': '71827398127398',
                    'capital_before_raise': '300_000',
                    'outsiders_equity_amount': '50_000',
                    'outsiders_equity_with_stock_right_denial_amount': '50_000',
                    'accumulated_profit_amount': '50_000',
                    'retained_earnings_amount': '50_000',
                    'revaluation_amount': '50_000',
                    'market_cap_before_raise': '600_000',
                }
            )
        with pytest.raises(KeyError):
            create_capital_raise_for_respective_portfolios(
                {
                    'security_id': determined_security.enigma_id,
                    'published_datetime': timezone.now(),
                    'tracing_number': '71827398127398',
                    'license_id': '71827398127398',
                    'capital_before_raise': '300_000',
                    'outsiders_equity_amount': '50_000',
                    'outsiders_equity_with_stock_right_denial_amount': '50_000',
                    'accumulated_profit_amount': '50_000',
                    'retained_earnings_amount': '50_000',
                    'revaluation_amount': '50_000',
                    'share_premium_amount': '50_000',
                }
            )
        with pytest.raises(KeyError):
            create_capital_raise_for_respective_portfolios(
                {
                    'security_id': determined_security.enigma_id,
                    'published_datetime': timezone.now(),
                    'tracing_number': '71827398127398',
                    'capital_before_raise': '300_000',
                    'outsiders_equity_amount': '50_000',
                    'outsiders_equity_with_stock_right_denial_amount': '50_000',
                    'accumulated_profit_amount': '50_000',
                    'retained_earnings_amount': '50_000',
                    'revaluation_amount': '50_000',
                    'share_premium_amount': '50_000',
                }
            )
        assert not CapitalRaise.objects.exists()
