import datetime
import zoneinfo
from unittest import mock

import pytest
from django.conf import settings
from django.core.exceptions import ObjectDoesNotExist

from actions.buys.models import Buy
from actions.dps.exceptions import DPSAlreadyExistsError
from actions.dps.utils import create_dps_for_respective_portfolios
from actions.dps.models import DPS
from actions.models import ActorChoice
from notifications.models import PortfolioNotification
from portfolios.models import Portfolio
from securities.models import SecurityChange


@pytest.fixture(autouse=True)
def mocked_security_change_on_commit():
    with mock.patch(
        'securities.models.security_change.transaction.on_commit', new=lambda fn: fn()
    ) as _fixture:
        yield _fixture


class TestDividendConsumers:
    def get_mocked_dividend_data(self, security):
        return {
            'security_id': security.enigma_id,
            'decision_date': '2023-12-02',
            'tracing_number': '71827398127398',
            'dps': '1000',
            'is_revised': False,
        }

    @pytest.mark.django_db()
    def test_portfoliosOwningTheSecurityExists_dividendEventPublished_DPSesCreated(
        self, portfolios, determined_security
    ):
        assert not DPS.objects.exists()
        for item in portfolios:
            Buy.objects.create_manual(
                portfolio=item,
                security=determined_security,
                inoperative_price=100,
                volume=100,
                total_value=100 * 100,
                datetime='2023-10-10 12:00:00',
            )
        dividend_data = self.get_mocked_dividend_data(determined_security)
        create_dps_for_respective_portfolios(
            dividend_data,
            portfolio_qs=Portfolio.objects.all(),
            tracing_number=dividend_data['tracing_number'],
            actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
        )
        for item in portfolios:
            dps = DPS.objects.get(portfolio=item)
            assert dps.security == determined_security
            assert dps.actor == ActorChoice.ENIGMA_EVENT_PUBLISHER

    @pytest.mark.django_db()
    def test_portfoliosOwningTheSecurityAfterDecisionDate_dividendEventPublished_DPSesCreated(
        self, portfolios, determined_security
    ):
        assert not DPS.objects.exists()
        for item in portfolios:
            Buy.objects.create_manual(
                portfolio=item,
                security=determined_security,
                inoperative_price=100,
                volume=100,
                total_value=100 * 100,
                datetime='2024-01-10 12:00:00',
            )

        dividend_data = self.get_mocked_dividend_data(determined_security)
        create_dps_for_respective_portfolios(
            dividend_data,
            portfolio_qs=Portfolio.objects.all(),
            tracing_number=dividend_data['tracing_number'],
            actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
        )
        assert DPS.objects.all().exists() is False

    @pytest.mark.django_db()
    def test_portfoliosOwningTheSecurityDoesNotExists_dividendEventPublished_noDPSCreated(
        self, portfolios, determined_security
    ):
        assert not DPS.objects.exists()
        dividend_data = self.get_mocked_dividend_data(determined_security)
        create_dps_for_respective_portfolios(
            dividend_data,
            portfolio_qs=Portfolio.objects.all(),
            tracing_number=dividend_data['tracing_number'],
            actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
        )
        assert not DPS.objects.exists()

    @pytest.mark.django_db()
    def test_portfoliosOwningTheSecurityExists_dividendEventWithInvalidDataPublished_errorRaised(
        self, portfolios, determined_security
    ):
        for item in portfolios:
            Buy.objects.create_manual(
                portfolio=item,
                security=determined_security,
                inoperative_price=100,
                volume=100,
                total_value=100 * 100,
                datetime='2023-10-10 12:00:00',
            )
        assert not DPS.objects.exists()
        with pytest.raises(ObjectDoesNotExist):
            create_dps_for_respective_portfolios(
                {
                    'security_id': 'asdasdad',
                    'decision_date': '2023-01-02',
                    'dps': '1000',
                    'tracing_number': '71827398127398',
                },
                portfolio_qs=Portfolio.objects.all(),
                tracing_number='71827398127398',
                actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
            )
        with pytest.raises(KeyError):
            create_dps_for_respective_portfolios(
                {
                    'security_id': determined_security.enigma_id,
                    'decision_date': '2023-01-02',
                    'tracing_number': '71827398127398',
                },
                portfolio_qs=Portfolio.objects.all(),
                tracing_number='71827398127398',
                actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
            )
        with pytest.raises(KeyError):
            create_dps_for_respective_portfolios(
                {
                    'security_id': determined_security.enigma_id,
                    'dps': '1000',
                    'decision_date': '2023-01-02',
                },
                portfolio_qs=Portfolio.objects.all(),
                tracing_number='71827398127398',
                actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
            )
        with pytest.raises(KeyError):
            create_dps_for_respective_portfolios(
                {
                    'security_id': determined_security.enigma_id,
                    'dps': '1000',
                    'tracing_number': '71827398127398',
                },
                portfolio_qs=Portfolio.objects.all(),
                tracing_number='71827398127398',
                actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
            )
        with pytest.raises(KeyError):
            create_dps_for_respective_portfolios(
                {
                    'decision_date': '2023-01-02',
                    'dps': '1000',
                    'tracing_number': '71827398127398',
                },
                portfolio_qs=Portfolio.objects.all(),
                tracing_number='71827398127398',
                actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
            )
        with pytest.raises(KeyError):
            create_dps_for_respective_portfolios(
                {},
                portfolio_qs=Portfolio.objects.all(),
                tracing_number=None,
                actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
            )
        assert not DPS.objects.exists()

    @pytest.mark.django_db()
    def test_portfoliosOwningNontradableVolumes_dividendEventPublished_noDPSCreated(
        self, single_portfolio, determined_security, dummy_action
    ):
        assert not DPS.objects.exists()
        SecurityChange.objects.create(
            portfolio=single_portfolio,
            security=determined_security,
            action=dummy_action,
            volume_change=1000,
            is_tradable=False,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        )

        dividend_data = self.get_mocked_dividend_data(determined_security)
        create_dps_for_respective_portfolios(
            dividend_data,
            portfolio_qs=Portfolio.objects.all(),
            tracing_number=dividend_data['tracing_number'],
            actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
        )

        assert not DPS.objects.exists()

    @pytest.mark.django_db()
    def test_portfoliosOwningBothTradableNonTradableShares_dividendEventPublished_someDPSCreated(
        self, single_portfolio, determined_security, dummy_action
    ):
        assert not DPS.objects.exists()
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
            volume=100,
            total_value=100 * 100,
            datetime='2023-10-10 12:00:00',
        )

        dividend_data = self.get_mocked_dividend_data(determined_security)
        create_dps_for_respective_portfolios(
            dividend_data,
            portfolio_qs=Portfolio.objects.all(),
            tracing_number=dividend_data['tracing_number'],
            actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
        )

        dps = DPS.objects.get(portfolio=single_portfolio)
        buy = Buy.objects.get(portfolio=single_portfolio)

        assert dps.security == determined_security
        assert dps.actor == ActorChoice.ENIGMA_EVENT_PUBLISHER
        assert dps.share_count == buy.volume

    @pytest.mark.django_db()
    def test_portfoliosOwningTheSecurityExists_dividendEventPublished_DPSesCreatedWithCorrectDesionDateAndPayday(
        self, portfolios, determined_security
    ):
        assert not DPS.objects.exists()
        for item in portfolios:
            Buy.objects.create_manual(
                portfolio=item,
                security=determined_security,
                inoperative_price=100,
                volume=100,
                total_value=100 * 100,
                datetime='2023-10-10 12:00:00',
            )

        dividend_data = self.get_mocked_dividend_data(determined_security)
        create_dps_for_respective_portfolios(
            dividend_data,
            portfolio_qs=Portfolio.objects.all(),
            tracing_number=dividend_data['tracing_number'],
            actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
        )

        expected_decision_datetime = datetime.datetime.combine(
            datetime.datetime.strptime(
                self.get_mocked_dividend_data(determined_security)['decision_date'],
                settings.DATE_STR_FORMAT,
            ),
            datetime.time(12, 0, 0),
            zoneinfo.ZoneInfo('Asia/Tehran'),
        )
        for item in portfolios:
            dps = DPS.objects.get(portfolio=item)
            assert dps.datetime == expected_decision_datetime
            assert dps.security == determined_security
            assert (
                dps.payday
                == (
                    expected_decision_datetime
                    + datetime.timedelta(days=DPS.DPS_DEFAULT_PAYDAY_IN_DAYS)
                ).date()
            )
            assert dps.actor == ActorChoice.ENIGMA_EVENT_PUBLISHER

    @pytest.mark.django_db()
    def test_dpsAlreadyExists_RevisedDPSOnSameDateCame_dpsUpdatedCorrectly(
        self,
        dps,
        determined_security,
        single_portfolio,
    ):
        assert DPS.objects.count() == 1
        assert DPS.objects.first().dividend_per_share == 2000
        dividend_data = {
            'security_id': determined_security.enigma_id,
            'decision_date': '2023-01-01',
            'tracing_number': '12312312312312',
            'dps': '1000',
            'is_revised': '1',
        }
        create_dps_for_respective_portfolios(
            dividend_data,
            portfolio_qs=Portfolio.objects.all(),
            tracing_number=dividend_data['tracing_number'],
            actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
        )

        assert DPS.objects.count() == 1
        the_dps = DPS.objects.first()
        assert the_dps.dividend_per_share == 1000
        assert the_dps.datetime.date() == datetime.date(2023, 1, 1)
        assert the_dps.tracing_number == dividend_data['tracing_number']
        assert the_dps.security == determined_security

    @pytest.mark.django_db()
    def test_dpsAlreadyExists_DPSOnSameDateCameWithFalseRevisedFlag_dpsAlreadyExistsErrorRaised(
        self,
        dps,
        determined_security,
        single_portfolio,
    ):
        assert DPS.objects.count() == 1
        assert DPS.objects.first().dividend_per_share == 2000
        dividend_data = {
            'security_id': determined_security.enigma_id,
            'decision_date': '2023-01-01',
            'tracing_number': '12312312312312',
            'dps': '1000',
            'is_revised': False,
        }
        with pytest.raises(DPSAlreadyExistsError):
            create_dps_for_respective_portfolios(
                dividend_data,
                portfolio_qs=Portfolio.objects.all(),
                tracing_number=dividend_data['tracing_number'],
                actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
            )

        assert DPS.objects.count() == 1

    @pytest.mark.django_db()
    def test_portfoliosOwningTheSecurityExists_dividendEventPublished_allPortfoliosNotificationCreated(
        self, portfolios, determined_security, snapshot
    ):
        assert not DPS.objects.exists()
        for item in portfolios:
            Buy.objects.create_manual(
                portfolio=item,
                security=determined_security,
                inoperative_price=100,
                volume=100,
                total_value=100 * 100,
                datetime='2023-10-10 12:00:00',
            )
        dividend_data = self.get_mocked_dividend_data(determined_security)
        create_dps_for_respective_portfolios(
            dividend_data,
            portfolio_qs=Portfolio.objects.all(),
            tracing_number=dividend_data['tracing_number'],
            actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
        )
        for item in portfolios:
            dps = DPS.objects.get(portfolio=item)
            assert dps.security == determined_security
            assert dps.actor == ActorChoice.ENIGMA_EVENT_PUBLISHER

            notif = PortfolioNotification.objects.filter(portfolio=item).first()
            snapshot.assert_match(notif.content)
