import uuid
from datetime import datetime

import pytest
from django.db import IntegrityError
from django.utils import timezone
from rest_framework import status
from rest_framework.reverse import reverse

from actions.buys.models import Buy
from actions.dps.models import DPS
from actions.models import ActorChoice, BaseAction


class TestActionGeneralScenarios:
    @pytest.mark.django_db()
    def test_createAction_portfolioNotValid_notFound(self, api_client_with_auth_header):
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:deposit:deposit-list',
                kwargs={
                    'portfolio_uuid': uuid.uuid4(),
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                issuance_nav_per_unit=100,
                issued_units=200,
            ),
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.django_db()
    def test_createNonManualAction_tracingNumberNotProvided_errorRaised(
        self, single_portfolio, determined_security
    ):
        with pytest.raises(IntegrityError):
            DPS.objects.create_with_explicit_actor(
                actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
                datetime=timezone.now(),
                portfolio=single_portfolio,
                dividend_per_share=100,
                share_count=100,
                security=determined_security,
            )
        with pytest.raises(IntegrityError):
            Buy.objects.create_with_explicit_actor(
                actor=ActorChoice.DDN_IMPORTER,
                portfolio=single_portfolio,
                security=determined_security,
                inoperative_price=100,
                volume=100,
                total_value=100 * 100,
                datetime='2024-01-10 12:00:00',
            )
        assert BaseAction.objects.count() == 0

    @pytest.mark.django_db()
    def test_createManualAction_actorNotSetExplicitly_errorRaised(
        self, single_portfolio, determined_security
    ):
        with pytest.raises(NotImplementedError):
            DPS.objects.create(
                actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
                datetime=timezone.now(),
                portfolio=single_portfolio,
                dividend_per_share=100,
                share_count=100,
                security=determined_security,
            )

    @pytest.mark.django_db()
    def test_createManualAction_actorSetExplicitly_correctActorSet(
        self, single_portfolio, determined_security
    ):
        dps = DPS.objects.create_with_explicit_actor(
            actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
            datetime=timezone.now(),
            portfolio=single_portfolio,
            dividend_per_share=100,
            share_count=100,
            security=determined_security,
            tracing_number=1231313,
        )
        assert dps.actor == ActorChoice.ENIGMA_EVENT_PUBLISHER

        dps = DPS.objects.create_with_explicit_actor(
            actor=ActorChoice.MANUAL,
            datetime=timezone.now(),
            portfolio=single_portfolio,
            dividend_per_share=100,
            share_count=100,
            security=determined_security,
            tracing_number=1231323113,
        )
        assert dps.actor == ActorChoice.MANUAL

        dps = DPS.objects.create_manual(
            datetime=timezone.now(),
            portfolio=single_portfolio,
            dividend_per_share=100,
            share_count=100,
            security=determined_security,
        )
        assert dps.actor == ActorChoice.MANUAL
