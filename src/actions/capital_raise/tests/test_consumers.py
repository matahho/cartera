import json
import datetime
import zoneinfo
from unittest import mock

import pytest
from django.conf import settings
from django.db import IntegrityError

from actions.buys.models import Buy
from actions.capital_raise.exceptions import CapitalRaiseAlreadyExistsError
from actions.capital_raise.models import CapitalRaise, CapitalRaiseRegistration
from actions.capital_raise.utils import (
    create_capital_raise_for_respective_portfolios,
)
from actions.capital_raise.utils import (
    create_capital_raise_registration_for_respective_portfolios,
)
from actions.models import ActorChoice
from notifications.models import UserNotification
from portfolios.models import Portfolio
from securities.models import SecurityChange
from actions.capital_raise.consumers.capital_raise import consume_capital_raises
from confluent_kafka import KafkaException


class TestCapitalRaiseConsumers:
    def get_mocked_capital_raise_data(self, security, decision_date):
        return {
            'security_id': security.enigma_id,
            'decision_date': str(decision_date),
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
            'is_revised': False,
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
                datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
            )

        capital_raise_data = self.get_mocked_capital_raise_data(
            determined_security, datetime.date(2023, 12, 2)
        )
        create_capital_raise_for_respective_portfolios(
            capital_raise_data=capital_raise_data,
            portfolio_qs=Portfolio.objects.all(),
            tracing_number=capital_raise_data['license_id'],
            actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
        )
        for item in portfolios:
            capital_raise = CapitalRaise.objects.get(portfolio=item)
            assert capital_raise.security == determined_security
            assert capital_raise.actor == ActorChoice.ENIGMA_EVENT_PUBLISHER

    @pytest.mark.django_db()
    def test_portfoliosOwningTheSecurityExistsAfterDecisionDate_capitalRaiseEventPublished_capitalRaisesCreated(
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
                datetime=datetime.datetime(2024, 1, 1, 12, 0, 0),
            )

        capital_raise_data = self.get_mocked_capital_raise_data(
            determined_security, datetime.date(2023, 12, 2)
        )
        create_capital_raise_for_respective_portfolios(
            capital_raise_data=capital_raise_data,
            portfolio_qs=Portfolio.objects.all(),
            tracing_number=capital_raise_data['license_id'],
            actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
        )
        assert CapitalRaise.objects.all().exists() is False

    @pytest.mark.django_db()
    def test_portfoliosOwningTheSecurityDoesNotExists_capitalRaiseEventPublished_noCapitalRaiseCreated(
        self,
        portfolios,
        determined_security,
        stock_right_security_with_original_security,
    ):
        assert not CapitalRaise.objects.exists()
        capital_raise_data = self.get_mocked_capital_raise_data(
            determined_security, datetime.date(2023, 12, 2)
        )
        create_capital_raise_for_respective_portfolios(
            capital_raise_data=capital_raise_data,
            portfolio_qs=Portfolio.objects.all(),
            tracing_number=capital_raise_data['license_id'],
            actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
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
                datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
            )
        assert not CapitalRaise.objects.exists()
        with pytest.raises(IntegrityError):
            create_capital_raise_for_respective_portfolios(
                {
                    'security_id': determined_security.enigma_id,
                    'decision_date': str(datetime.date(2023, 1, 2)),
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
                    'is_revised': False,
                },
                portfolio_qs=Portfolio.objects.all(),
                tracing_number='71827398127398',
                actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
            )
        with pytest.raises(IntegrityError):
            create_capital_raise_for_respective_portfolios(
                {
                    'security_id': determined_security.enigma_id,
                    'decision_date': str(datetime.date(2023, 1, 2)),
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
                    'is_revised': False,
                },
                portfolio_qs=Portfolio.objects.all(),
                tracing_number='71827398127398',
                actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
            )
        assert not CapitalRaise.objects.exists()

    @pytest.mark.django_db()
    def test_portfoliosOwningNontradableVolumes_capitalRaiseEventPublished_CapitalRaisesCreated(
        self,
        single_portfolio,
        determined_security,
        dummy_action,
        stock_right_security_with_original_security,
    ):
        assert not CapitalRaise.objects.exists()

        SecurityChange.objects.create(
            portfolio=single_portfolio,
            security=determined_security,
            action=dummy_action,
            volume_change=1000,
            is_tradable=False,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )

        capital_raise_data = self.get_mocked_capital_raise_data(
            determined_security, datetime.date(2023, 12, 2)
        )
        create_capital_raise_for_respective_portfolios(
            capital_raise_data=capital_raise_data,
            portfolio_qs=Portfolio.objects.all(),
            tracing_number=capital_raise_data['license_id'],
            actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
        )
        assert CapitalRaise.objects.count() == 1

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
                datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
            )
        assert not CapitalRaise.objects.exists()
        create_capital_raise_for_respective_portfolios(
            {
                'security_id': determined_security.enigma_id,
                'decision_date': str(datetime.date(2023, 1, 2)),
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
                'is_revised': False,
            },
            portfolio_qs=Portfolio.objects.all(),
            tracing_number='71827398127398',
            actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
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
                datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
            )
        assert not CapitalRaise.objects.exists()
        with pytest.raises(KeyError):
            create_capital_raise_for_respective_portfolios(
                {
                    'decision_date': str(datetime.date(2023, 1, 2)),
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
                    'is_revised': False,
                },
                portfolio_qs=Portfolio.objects.all(),
                tracing_number='71827398127398',
                actor=ActorChoice.DDN_IMPORTER,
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
                    'is_revised': False,
                },
                portfolio_qs=Portfolio.objects.all(),
                tracing_number='71827398127398',
                actor=ActorChoice.DDN_IMPORTER,
            )
        with pytest.raises(TypeError):
            create_capital_raise_for_respective_portfolios(
                {
                    'security_id': determined_security.enigma_id,
                    'decision_date': str(datetime.date(2023, 1, 2)),
                    'capital_before_raise': '300_000',
                    'outsiders_equity_amount': '50_000',
                    'outsiders_equity_with_stock_right_denial_amount': '50_000',
                    'accumulated_profit_amount': '50_000',
                    'retained_earnings_amount': '50_000',
                    'revaluation_amount': '50_000',
                    'share_premium_amount': '50_000',
                    'market_cap_before_raise': '600_000',
                    'is_revised': False,
                },
                portfolio_qs=Portfolio.objects.all(),
                actor=ActorChoice.DDN_IMPORTER,
            )
        with pytest.raises(KeyError):
            create_capital_raise_for_respective_portfolios(
                {
                    'security_id': determined_security.enigma_id,
                    'tracing_number': '71827398127398',
                    'decision_date': str(datetime.date(2023, 1, 2)),
                    'license_id': '71827398127398',
                    'outsiders_equity_amount': '50_000',
                    'outsiders_equity_with_stock_right_denial_amount': '50_000',
                    'accumulated_profit_amount': '50_000',
                    'retained_earnings_amount': '50_000',
                    'revaluation_amount': '50_000',
                    'share_premium_amount': '50_000',
                    'market_cap_before_raise': '600_000',
                    'is_revised': False,
                },
                portfolio_qs=Portfolio.objects.all(),
                tracing_number='71827398127398',
                actor=ActorChoice.DDN_IMPORTER,
            )
        with pytest.raises(KeyError):
            create_capital_raise_for_respective_portfolios(
                {
                    'security_id': determined_security.enigma_id,
                    'decision_date': str(datetime.date(2023, 1, 2)),
                    'tracing_number': '71827398127398',
                    'license_id': '71827398127398',
                    'capital_before_raise': '300_000',
                    'outsiders_equity_with_stock_right_denial_amount': '50_000',
                    'accumulated_profit_amount': '50_000',
                    'retained_earnings_amount': '50_000',
                    'revaluation_amount': '50_000',
                    'share_premium_amount': '50_000',
                    'market_cap_before_raise': '600_000',
                    'is_revised': False,
                },
                portfolio_qs=Portfolio.objects.all(),
                tracing_number='71827398127398',
                actor=ActorChoice.DDN_IMPORTER,
            )
        with pytest.raises(KeyError):
            create_capital_raise_for_respective_portfolios(
                {
                    'security_id': determined_security.enigma_id,
                    'decision_date': str(datetime.date(2023, 1, 2)),
                    'tracing_number': '71827398127398',
                    'license_id': '71827398127398',
                    'capital_before_raise': '300_000',
                    'outsiders_equity_amount': '50_000',
                    'accumulated_profit_amount': '50_000',
                    'retained_earnings_amount': '50_000',
                    'revaluation_amount': '50_000',
                    'share_premium_amount': '50_000',
                    'market_cap_before_raise': '600_000',
                    'is_revised': False,
                },
                portfolio_qs=Portfolio.objects.all(),
                tracing_number='71827398127398',
                actor=ActorChoice.DDN_IMPORTER,
            )
        with pytest.raises(KeyError):
            create_capital_raise_for_respective_portfolios(
                {
                    'security_id': determined_security.enigma_id,
                    'decision_date': str(datetime.date(2023, 1, 2)),
                    'tracing_number': '71827398127398',
                    'license_id': '71827398127398',
                    'capital_before_raise': '300_000',
                    'outsiders_equity_amount': '50_000',
                    'outsiders_equity_with_stock_right_denial_amount': '50_000',
                    'retained_earnings_amount': '50_000',
                    'revaluation_amount': '50_000',
                    'share_premium_amount': '50_000',
                    'market_cap_before_raise': '600_000',
                    'is_revised': False,
                },
                portfolio_qs=Portfolio.objects.all(),
                tracing_number='71827398127398',
                actor=ActorChoice.DDN_IMPORTER,
            )
        with pytest.raises(KeyError):
            create_capital_raise_for_respective_portfolios(
                {
                    'security_id': determined_security.enigma_id,
                    'decision_date': str(datetime.date(2023, 1, 2)),
                    'tracing_number': '71827398127398',
                    'license_id': '71827398127398',
                    'capital_before_raise': '300_000',
                    'outsiders_equity_amount': '50_000',
                    'outsiders_equity_with_stock_right_denial_amount': '50_000',
                    'retained_earnings_amount': '50_000',
                    'revaluation_amount': '50_000',
                    'share_premium_amount': '50_000',
                    'market_cap_before_raise': '600_000',
                    'is_revised': False,
                },
                portfolio_qs=Portfolio.objects.all(),
                tracing_number='71827398127398',
                actor=ActorChoice.DDN_IMPORTER,
            )
        with pytest.raises(KeyError):
            create_capital_raise_for_respective_portfolios(
                {
                    'security_id': determined_security.enigma_id,
                    'decision_date': str(datetime.date(2023, 1, 2)),
                    'tracing_number': '71827398127398',
                    'license_id': '71827398127398',
                    'capital_before_raise': '300_000',
                    'outsiders_equity_amount': '50_000',
                    'outsiders_equity_with_stock_right_denial_amount': '50_000',
                    'accumulated_profit_amount': '50_000',
                    'revaluation_amount': '50_000',
                    'share_premium_amount': '50_000',
                    'market_cap_before_raise': '600_000',
                    'is_revised': False,
                },
                portfolio_qs=Portfolio.objects.all(),
                tracing_number='71827398127398',
                actor=ActorChoice.DDN_IMPORTER,
            )
        with pytest.raises(KeyError):
            create_capital_raise_for_respective_portfolios(
                {
                    'security_id': determined_security.enigma_id,
                    'decision_date': str(datetime.date(2023, 1, 2)),
                    'tracing_number': '71827398127398',
                    'license_id': '71827398127398',
                    'capital_before_raise': '300_000',
                    'outsiders_equity_amount': '50_000',
                    'outsiders_equity_with_stock_right_denial_amount': '50_000',
                    'accumulated_profit_amount': '50_000',
                    'retained_earnings_amount': '50_000',
                    'share_premium_amount': '50_000',
                    'market_cap_before_raise': '600_000',
                    'is_revised': False,
                },
                portfolio_qs=Portfolio.objects.all(),
                tracing_number='71827398127398',
                actor=ActorChoice.DDN_IMPORTER,
            )
        with pytest.raises(KeyError):
            create_capital_raise_for_respective_portfolios(
                {
                    'security_id': determined_security.enigma_id,
                    'decision_date': str(datetime.date(2023, 1, 2)),
                    'tracing_number': '71827398127398',
                    'license_id': '71827398127398',
                    'capital_before_raise': '300_000',
                    'outsiders_equity_amount': '50_000',
                    'outsiders_equity_with_stock_right_denial_amount': '50_000',
                    'accumulated_profit_amount': '50_000',
                    'retained_earnings_amount': '50_000',
                    'revaluation_amount': '50_000',
                    'market_cap_before_raise': '600_000',
                    'is_revised': False,
                },
                portfolio_qs=Portfolio.objects.all(),
                tracing_number='71827398127398',
                actor=ActorChoice.DDN_IMPORTER,
            )
        with pytest.raises(KeyError):
            create_capital_raise_for_respective_portfolios(
                {
                    'security_id': determined_security.enigma_id,
                    'decision_date': str(datetime.date(2023, 1, 2)),
                    'tracing_number': '71827398127398',
                    'license_id': '71827398127398',
                    'capital_before_raise': '300_000',
                    'outsiders_equity_amount': '50_000',
                    'outsiders_equity_with_stock_right_denial_amount': '50_000',
                    'accumulated_profit_amount': '50_000',
                    'retained_earnings_amount': '50_000',
                    'revaluation_amount': '50_000',
                    'share_premium_amount': '50_000',
                    'is_revised': False,
                },
                portfolio_qs=Portfolio.objects.all(),
                tracing_number='71827398127398',
                actor=ActorChoice.DDN_IMPORTER,
            )
        with pytest.raises(KeyError):
            create_capital_raise_for_respective_portfolios(
                {
                    'security_id': determined_security.enigma_id,
                    'decision_date': str(datetime.date(2023, 1, 2)),
                    'tracing_number': '71827398127398',
                    'capital_before_raise': '300_000',
                    'outsiders_equity_amount': '50_000',
                    'outsiders_equity_with_stock_right_denial_amount': '50_000',
                    'accumulated_profit_amount': '50_000',
                    'retained_earnings_amount': '50_000',
                    'revaluation_amount': '50_000',
                    'share_premium_amount': '50_000',
                    'is_revised': False,
                },
                portfolio_qs=Portfolio.objects.all(),
                tracing_number='71827398127398',
                actor=ActorChoice.DDN_IMPORTER,
            )
        assert not CapitalRaise.objects.exists()

    @pytest.mark.django_db()
    def test_portfoliosOwningBothTradableNonTradableShares_capitalRaiseEventPublished_someCapitalRaisesCreated(
        self,
        single_portfolio,
        determined_security,
        dummy_action,
        stock_right_security_with_original_security,
    ):
        assert not CapitalRaise.objects.exists()
        SecurityChange.objects.create(
            portfolio=single_portfolio,
            security=determined_security,
            action=dummy_action,
            volume_change=1000,
            is_tradable=False,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )

        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            inoperative_price=100,
            volume=250,
            total_value=100 * 100,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )

        capital_raise_data = self.get_mocked_capital_raise_data(
            determined_security, datetime.date(2023, 12, 2)
        )
        create_capital_raise_for_respective_portfolios(
            capital_raise_data=capital_raise_data,
            portfolio_qs=Portfolio.objects.all(),
            tracing_number=capital_raise_data['license_id'],
            actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
        )

        capital_raise = CapitalRaise.objects.get(portfolio=single_portfolio)

        assert capital_raise.security == determined_security
        assert capital_raise.actor == ActorChoice.ENIGMA_EVENT_PUBLISHER
        assert capital_raise.owned_shares_count_before_raise == 1250

    @pytest.mark.django_db()
    def test_portfoliosOwningTheSecurityExists_capitalRaiseEventPublished_capitalRaisesCreatedWithCorrectDecisionDate(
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
                datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
            )

        capital_raise_data = self.get_mocked_capital_raise_data(
            determined_security, datetime.date(2023, 12, 2)
        )
        create_capital_raise_for_respective_portfolios(
            capital_raise_data=capital_raise_data,
            portfolio_qs=Portfolio.objects.all(),
            tracing_number=capital_raise_data['license_id'],
            actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
        )
        expected_decision_datetime = datetime.datetime.combine(
            datetime.datetime.strptime(
                self.get_mocked_capital_raise_data(
                    determined_security, datetime.date(2023, 12, 2)
                )['decision_date'],
                settings.DATE_STR_FORMAT,
            ),
            datetime.time(12, 0, 0),
            zoneinfo.ZoneInfo('Asia/Tehran'),
        )
        for item in portfolios:
            capital_raise = CapitalRaise.objects.get(portfolio=item)
            assert capital_raise.datetime == expected_decision_datetime
            assert capital_raise.security == determined_security
            assert capital_raise.actor == ActorChoice.ENIGMA_EVENT_PUBLISHER

    @pytest.mark.django_db()
    def test_capitalRaiseAlreadyExists_addRevisedCapitalRaiseOnSameDay_theCaptilRaiseUpdatedCorrectlyBasedOnNewData(
        self,
        capital_raise,
        determined_security,
        single_portfolio,
    ):
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            inoperative_price=100,
            volume=100,
            total_value=100 * 100,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )

        assert CapitalRaise.objects.count() == 1
        assert CapitalRaise.objects.first().market_cap_before_raise == 300_000
        assert CapitalRaise.objects.first().capital_before_raise == 100_000

        capital_raise_data = {
            'security_id': determined_security.enigma_id,
            'decision_date': '2023-01-01',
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
            'is_revised': '1',
        }

        create_capital_raise_for_respective_portfolios(
            capital_raise_data,
            portfolio_qs=Portfolio.objects.all(),
            tracing_number='23123123123123',
            actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
        )

        assert CapitalRaise.objects.count() == 1
        assert CapitalRaise.objects.first().market_cap_before_raise == 600_000
        assert CapitalRaise.objects.first().capital_before_raise == 300_000

    @pytest.mark.django_db()
    def test_portfoliosOwningTheSecurityExists_capitalRaiseWithInvalidDataPublished_noCapitalRaisesCreated(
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
                datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
            )

        capital_raise_data = {
            'security_id': determined_security.enigma_id,
            'decision_date': str(datetime.date(2023, 12, 2)),
            'tracing_number': '71827398127398',
            'license_id': '71827398127398',
            'capital_before_raise': '300_000',
            'outsiders_equity_amount': '0',
            'outsiders_equity_with_stock_right_denial_amount': '0',
            'accumulated_profit_amount': '0',
            'retained_earnings_amount': '0',
            'revaluation_amount': '0',
            'share_premium_amount': '0',
            'market_cap_before_raise': '0',
            'is_revised': False,
        }
        create_capital_raise_for_respective_portfolios(
            capital_raise_data=capital_raise_data,
            portfolio_qs=Portfolio.objects.all(),
            tracing_number=capital_raise_data['license_id'],
            actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
        )
        assert not CapitalRaise.objects.exists()

        capital_raise_data = {
            'security_id': determined_security.enigma_id,
            'decision_date': str(datetime.date(2023, 12, 2)),
            'tracing_number': '71827398127398',
            'license_id': '71827398127398',
            'capital_before_raise': '0',
            'outsiders_equity_amount': '300_000_000',
            'outsiders_equity_with_stock_right_denial_amount': '0',
            'accumulated_profit_amount': '0',
            'retained_earnings_amount': '0',
            'revaluation_amount': '0',
            'share_premium_amount': '0',
            'market_cap_before_raise': '0',
            'is_revised': False,
        }
        create_capital_raise_for_respective_portfolios(
            capital_raise_data=capital_raise_data,
            portfolio_qs=Portfolio.objects.all(),
            tracing_number=capital_raise_data['license_id'],
            actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
        )

    @pytest.mark.django_db()
    def test_capitalRaiseAlreadyExists_CapitalRaiseOnSameDayWithFalseRevisedFlag_capitalRaiseAlreadyExistsErrorRaised(
        self,
        capital_raise,
        determined_security,
        single_portfolio,
    ):
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            inoperative_price=100,
            volume=100,
            total_value=100 * 100,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )

        assert CapitalRaise.objects.count() == 1
        assert CapitalRaise.objects.first().market_cap_before_raise == 300_000
        assert CapitalRaise.objects.first().capital_before_raise == 100_000

        capital_raise_data = {
            'security_id': determined_security.enigma_id,
            'decision_date': '2023-01-01',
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
            'is_revised': False,
        }
        with pytest.raises(CapitalRaiseAlreadyExistsError):
            create_capital_raise_for_respective_portfolios(
                capital_raise_data,
                portfolio_qs=Portfolio.objects.all(),
                tracing_number='23123123123123',
                actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
            )

        assert CapitalRaise.objects.count() == 1

    @pytest.mark.django_db()
    def test_portfoliosOwningTheSecurityExists_capitalRaiseEventPublished_allPortfoliosNotificationCreated(
        self,
        portfolios,
        determined_security,
        stock_right_security_with_original_security,
        snapshot,
    ):
        assert not CapitalRaise.objects.exists()
        for item in portfolios:
            Buy.objects.create_manual(
                portfolio=item,
                security=determined_security,
                inoperative_price=100,
                volume=100,
                total_value=100 * 100,
                datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
            )

        capital_raise_data = self.get_mocked_capital_raise_data(
            determined_security, datetime.date(2023, 12, 2)
        )
        create_capital_raise_for_respective_portfolios(
            capital_raise_data=capital_raise_data,
            portfolio_qs=Portfolio.objects.all(),
            tracing_number=capital_raise_data['license_id'],
            actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
        )
        for item in portfolios:
            capital_raise = CapitalRaise.objects.get(portfolio=item)
            assert capital_raise.security == determined_security
            assert capital_raise.actor == ActorChoice.ENIGMA_EVENT_PUBLISHER

            notif = UserNotification.objects.filter(portfolio=item).first()
            snapshot.assert_match(notif.content)

    @pytest.mark.django_db()
    def test_aPortfolioOwningTheSecurityExists_capitalRaiseEventPublished_notificationForAllOFItsUsersCreated(
        self,
        single_portfolio,
        determined_security,
        stock_right_security_with_original_security,
        single_portfolio_multiple_users,
        snapshot,
    ):
        assert not CapitalRaise.objects.exists()
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            inoperative_price=100,
            volume=100,
            total_value=100 * 100,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )
        capital_raise_data = self.get_mocked_capital_raise_data(
            determined_security, datetime.date(2023, 12, 2)
        )
        create_capital_raise_for_respective_portfolios(
            capital_raise_data=capital_raise_data,
            portfolio_qs=Portfolio.objects.all(),
            tracing_number=capital_raise_data['license_id'],
            actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
        )

        capital_raise = CapitalRaise.objects.get(portfolio=single_portfolio)
        assert capital_raise.security == determined_security
        assert capital_raise.actor == ActorChoice.ENIGMA_EVENT_PUBLISHER

        notif = UserNotification.objects.filter(portfolio=single_portfolio).first()
        snapshot.assert_match(notif.content)

        notifications = UserNotification.objects.filter(portfolio=single_portfolio)
        for user in single_portfolio_multiple_users:
            assert notifications.filter(user=user).count() == 1

    @mock.patch('actions.capital_raise.consumers.capital_raise.CarteraKafkaConsumer')
    @pytest.mark.django_db()
    def test_capitalRaiseExists_revisedZeroSumCapitalRaiseConsumed_oldCapitalRaiseDeletedAndNoNewOneCreated(
        self,
        cartera_kafka_consumer_mock,
        capital_raise,
        determined_security,
        single_portfolio,
    ):
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            inoperative_price=100,
            volume=100,
            total_value=100 * 100,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )

        assert CapitalRaise.objects.count() == 1
        existing_capital_raise_id = capital_raise.id

        capital_raise_data = {
            'security_id': determined_security.enigma_id,
            'decision_date': '2023-01-01',
            'tracing_number': '71827398127398',
            'license_id': '71827398127398',
            'capital_before_raise': '300_000',
            'outsiders_equity_amount': '0',
            'outsiders_equity_with_stock_right_denial_amount': '0',
            'accumulated_profit_amount': '0',
            'retained_earnings_amount': '0',
            'revaluation_amount': '0',
            'share_premium_amount': '0',
            'market_cap_before_raise': '600_000',
            'is_revised': '1',
        }
        msg_mock = mock.Mock()
        msg_mock.error.return_value = None
        msg_mock.value.return_value = json.dumps(capital_raise_data).encode('utf-8')

        consumer_instance = cartera_kafka_consumer_mock.return_value
        consumer_instance.poll.side_effect = [msg_mock, RuntimeError('stop-consumer')]

        with pytest.raises(RuntimeError, match='stop-consumer'):
            consume_capital_raises()

        assert CapitalRaise.objects.count() == 0
        assert not CapitalRaise.objects.filter(id=existing_capital_raise_id).exists()

    @mock.patch('actions.capital_raise.consumers.capital_raise.CarteraKafkaConsumer')
    @pytest.mark.django_db()
    def test_thereIsKafkaException_tryToCreateCapitalRaiseConsumer_errorLogged(
        self, cartera_kafka_consumer_mock, caplog
    ):
        cartera_kafka_consumer_mock.side_effect = KafkaException(
            'A KafkaException for test'
        )

        consume_capital_raises()

        assert 'Kafka connection failed while consuming capital raise' in caplog.text


class TestCapitalRaiseRegistrationConsumer:
    def get_mocked_capital_raise_registration_data(self, security):
        return {
            'security_id': security.enigma_id,
            'registration_date': str(datetime.date(2023, 1, 2)),
            'license_id': 'a-trace-num',
            'is_revised': False,
        }

    @pytest.mark.django_db()
    def test_portfoliosOwningCapitalRaiseExists_capitalRaiseRegistrationEventPublished_capitalRaisesRegistrationCreated(
        self,
        portfolios,
        determined_security,
        stock_right_security_with_original_security,
    ):
        assert not CapitalRaiseRegistration.objects.exists()
        for item in portfolios:
            Buy.objects.create_manual(
                portfolio=item,
                security=determined_security,
                volume=10,
                datetime=datetime.datetime(2022, 12, 1, 12, 0, 0),
                inoperative_price=100,
                total_value=100 * 10,
            )
            CapitalRaise.objects.create_with_explicit_actor(
                portfolio=item,
                actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
                tracing_number='a-trace-num',
                security=determined_security,
                stock_right_security=stock_right_security_with_original_security,
                market_cap_before_raise=300_000,
                capital_before_raise=100_000,
                outsiders_equity_amount=50_000,
                retained_earnings_amount=50_000,
                datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
                owned_shares_count_before_raise=10,
            )
        capital_raise_registration_data = (
            self.get_mocked_capital_raise_registration_data(determined_security)
        )
        create_capital_raise_registration_for_respective_portfolios(
            capital_raise_registration_data,
            portfolio_qs=Portfolio.objects.all(),
            tracing_number=capital_raise_registration_data['license_id'],
            actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
        )
        for item in portfolios:
            capital_raise_registration = CapitalRaiseRegistration.objects.get(
                portfolio=item
            )
            assert capital_raise_registration.security == determined_security
            assert (
                capital_raise_registration.actor == ActorChoice.ENIGMA_EVENT_PUBLISHER
            )

    @pytest.mark.django_db()
    def test_portfoliosWithCapitalRaiseExists_capitalRaiseRegistrationEventWithInvalidDataPublished_errorRaised(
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
                datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
            )
        assert not CapitalRaise.objects.exists()
        with pytest.raises(KeyError):
            create_capital_raise_registration_for_respective_portfolios(
                {
                    'registration_date': str(datetime.date(2023, 1, 2)),
                    'license_id': '71827398127398',
                    'is_revised': False,
                },
                portfolio_qs=Portfolio.objects.all(),
                tracing_number='71827398127398',
                actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
            )
        with pytest.raises(KeyError):
            create_capital_raise_registration_for_respective_portfolios(
                {
                    'security_id': determined_security.enigma_id,
                    'license_id': '71827398127398',
                    'is_revised': False,
                },
                portfolio_qs=Portfolio.objects.all(),
                tracing_number='71827398127398',
                actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
            )
        with pytest.raises(KeyError):
            create_capital_raise_registration_for_respective_portfolios(
                {
                    'security_id': determined_security.enigma_id,
                    'registration_date': str(datetime.date(2023, 1, 2)),
                    'is_revised': False,
                },
                portfolio_qs=Portfolio.objects.all(),
                tracing_number='71827398127398',
                actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
            )

        assert not CapitalRaise.objects.exists()

    @pytest.mark.django_db()
    def test_portfoliosOwningTheCapitalRaiseDoesNotExists_capitalRaiseRegistrationEventPublished_noRegistrationCreated(
        self,
        portfolios,
        determined_security,
        stock_right_security_with_original_security,
    ):
        assert not CapitalRaiseRegistration.objects.exists()
        capital_raise_registration_data = (
            self.get_mocked_capital_raise_registration_data(determined_security)
        )
        create_capital_raise_registration_for_respective_portfolios(
            capital_raise_registration_data,
            portfolio_qs=Portfolio.objects.all(),
            tracing_number=capital_raise_registration_data['license_id'],
            actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
        )
        assert not CapitalRaiseRegistration.objects.exists()

    @pytest.mark.django_db()
    def test_portfolioOwningSomeNonTradeableStocks_capitalRaiseRegistrationEventPublished_registrationCreated(
        self, single_portfolio, determined_security, dummy_action
    ):
        assert not CapitalRaiseRegistration.objects.exists()

        SecurityChange.objects.create(
            portfolio=single_portfolio,
            security=determined_security,
            action=dummy_action,
            volume_change=1000,
            is_tradable=False,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )
        capital_raise_registration_data = (
            self.get_mocked_capital_raise_registration_data(determined_security)
        )
        create_capital_raise_registration_for_respective_portfolios(
            capital_raise_registration_data,
            portfolio_qs=Portfolio.objects.all(),
            tracing_number=capital_raise_registration_data['license_id'],
            actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
        )

        assert CapitalRaiseRegistration.objects.count() == 1
        assert (
            CapitalRaiseRegistration.objects.first().registered_bonus_shares_count
            == 1000
        )

    @pytest.mark.django_db()
    def test_multiplePortfolioshaveNonTradeable_capitalRaiseRegistrationEventCame_registrationCreatedCorrectlyForEach(
        self, portfolios, determined_security, dummy_action
    ):
        SecurityChange.objects.create(
            portfolio=portfolios[0],
            security=determined_security,
            action=dummy_action,
            volume_change=1000,
            is_tradable=False,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )

        SecurityChange.objects.create(
            portfolio=portfolios[0],
            security=determined_security,
            action=dummy_action,
            volume_change=5000,
            is_tradable=False,
            datetime=datetime.datetime(2023, 2, 1, 12, 0, 0),
        )

        SecurityChange.objects.create(
            portfolio=portfolios[1],
            security=determined_security,
            action=dummy_action,
            volume_change=2000,
            is_tradable=False,
            datetime=datetime.datetime(2023, 3, 1, 12, 0, 0),
        )

        capital_raise_registration_data = (
            self.get_mocked_capital_raise_registration_data(determined_security)
        )
        create_capital_raise_registration_for_respective_portfolios(
            capital_raise_registration_data,
            portfolio_qs=Portfolio.objects.all(),
            tracing_number=capital_raise_registration_data['license_id'],
            actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
        )
        assert CapitalRaiseRegistration.objects.count() == 1
        assert (
            CapitalRaiseRegistration.objects.all()[0].registered_bonus_shares_count
            == 1000
        )
        assert CapitalRaiseRegistration.objects.all()[0].portfolio == portfolios[0]

    @pytest.mark.django_db()
    def test_portfolioDoesNotOwnUntradableSecurity_createCRRegistrationCalled_noRegistrationCreated(
        self, single_portfolio, determined_security, dummy_action
    ):
        assert not CapitalRaiseRegistration.objects.exists()
        SecurityChange.objects.create(
            security=determined_security,
            portfolio=single_portfolio,
            volume_change=100,
            is_tradable=False,
            datetime=datetime.datetime(2023, 1, 1, 10, 10, 10),
            action=dummy_action,
        )
        SecurityChange.objects.create(
            security=determined_security,
            portfolio=single_portfolio,
            volume_change=-100,
            is_tradable=False,
            datetime=datetime.datetime(2023, 1, 1, 10, 20, 10),
            action=dummy_action,
        )
        SecurityChange.objects.create(
            security=determined_security,
            portfolio=single_portfolio,
            volume_change=100,
            is_tradable=True,
            datetime=datetime.datetime(2023, 1, 1, 10, 20, 10),
            action=dummy_action,
        )
        capital_raise_registration_data = (
            self.get_mocked_capital_raise_registration_data(determined_security)
        )
        create_capital_raise_registration_for_respective_portfolios(
            capital_raise_registration_data,
            portfolio_qs=Portfolio.objects.all(),
            tracing_number=capital_raise_registration_data['license_id'],
            actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
        )
        assert not CapitalRaiseRegistration.objects.exists()

    @pytest.mark.django_db()
    def test_portfoliosOwningCapitalRaiseExists_capitalRaiseRegistrationEventPublished_allPortfoliosNotificationCreated(
        self,
        portfolios,
        determined_security,
        stock_right_security_with_original_security,
        snapshot,
    ):
        assert not CapitalRaiseRegistration.objects.exists()
        for item in portfolios:
            Buy.objects.create_manual(
                portfolio=item,
                security=determined_security,
                volume=10,
                datetime=datetime.datetime(2022, 12, 1, 12, 0, 0),
                inoperative_price=100,
                total_value=100 * 10,
            )
            CapitalRaise.objects.create_with_explicit_actor(
                portfolio=item,
                actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
                tracing_number='a-trace-num',
                security=determined_security,
                stock_right_security=stock_right_security_with_original_security,
                market_cap_before_raise=300_000,
                capital_before_raise=100_000,
                outsiders_equity_amount=50_000,
                retained_earnings_amount=50_000,
                datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
                owned_shares_count_before_raise=10,
            )
        capital_raise_registration_data = (
            self.get_mocked_capital_raise_registration_data(determined_security)
        )
        create_capital_raise_registration_for_respective_portfolios(
            capital_raise_registration_data,
            portfolio_qs=Portfolio.objects.all(),
            tracing_number=capital_raise_registration_data['license_id'],
            actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
        )
        for item in portfolios:
            capital_raise_registration = CapitalRaiseRegistration.objects.get(
                portfolio=item
            )
            assert capital_raise_registration.security == determined_security
            assert (
                capital_raise_registration.actor == ActorChoice.ENIGMA_EVENT_PUBLISHER
            )

            notif = UserNotification.objects.filter(portfolio=item).first()
            snapshot.assert_match(notif.content)
