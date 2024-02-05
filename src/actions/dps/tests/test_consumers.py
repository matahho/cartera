import pytest
from django.utils import timezone

from actions.buys.models import Buy
from actions.dps.consumers import create_dps_for_respective_portfolios
from actions.dps.models import DPS
from actions.models import ActorChoice


class TestDividendConsumers:
    def get_mocked_dividend_data(self, security):
        return {
            'security_id': security.enigma_id,
            'published_datetime': timezone.now(),
            'tracing_number': '71827398127398',
            'dps': '1000',
        }

    @pytest.mark.django_db()
    def test_portfoliosOwningTheSecurityExists_dividendEventPublished_DPSesCreated(
        self, portfolios, determined_security
    ):
        assert not DPS.objects.exists()
        for item in portfolios:
            Buy.objects.create(
                portfolio=item,
                security=determined_security,
                price=100,
                volume=100,
                datetime=timezone.now(),
            )

        create_dps_for_respective_portfolios(
            self.get_mocked_dividend_data(determined_security)
        )
        for item in portfolios:
            dps = DPS.objects.get(portfolio=item)
            assert dps.security == determined_security
            assert dps.actor == ActorChoice.ENIGMA_EVENT_PUBLISHER

    @pytest.mark.django_db()
    def test_portfoliosOwningTheSecurityDoesNotExists_dividendEventPublished_noDPSCreated(
        self, portfolios, determined_security
    ):
        assert not DPS.objects.exists()
        create_dps_for_respective_portfolios(
            self.get_mocked_dividend_data(determined_security)
        )
        assert not DPS.objects.exists()

    @pytest.mark.django_db()
    def test_portfoliosOwningTheSecurityExists_dividendEventWithInvalidDataPublished_errorRaised(
        self, portfolios, determined_security
    ):
        for item in portfolios:
            Buy.objects.create(
                portfolio=item,
                security=determined_security,
                price=100,
                volume=100,
                datetime=timezone.now(),
            )
        assert not DPS.objects.exists()
        create_dps_for_respective_portfolios(
            {
                'security_id': 'asdasdad',
                'published_datetime': timezone.now(),
                'dps': '1000',
                'tracing_number': '71827398127398',
            }
        )
        with pytest.raises(KeyError):
            create_dps_for_respective_portfolios(
                {
                    'security_id': determined_security.enigma_id,
                    'published_datetime': timezone.now(),
                    'tracing_number': '71827398127398',
                }
            )
        with pytest.raises(KeyError):
            create_dps_for_respective_portfolios(
                {
                    'security_id': determined_security.enigma_id,
                    'dps': '1000',
                    'tracing_number': '71827398127398',
                }
            )
        with pytest.raises(KeyError):
            create_dps_for_respective_portfolios({})
        assert not DPS.objects.exists()
