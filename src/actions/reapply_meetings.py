from action_importers.ddn.appliers.capital_raise_applier import CapitalRaiseApplier
from action_importers.ddn.appliers.capital_raise_registration_applier import (
    CapitalRaiseRegistrationApplier,
)
from action_importers.ddn.appliers.dps_applier import DPSApplier
from actions.capital_raise.models import CapitalRaise, CapitalRaiseRegistration
from actions.dps.models import DPS
from actions.exceptions import NotWithMeetingSideEffectActionError
from actions.mixins import (
    ActionModelWithMeetingSideEffectMixin,
    ActionModelWithMeetingSideEffectProtocol,
)
from actions.models import ActorChoice
from actions.models import BaseAction
from typing import List


def reapply_meetings_side_effect(action):
    if not (
        isinstance(action, BaseAction)
        and isinstance(action, ActionModelWithMeetingSideEffectMixin)
    ):
        raise NotWithMeetingSideEffectActionError

    action: ActionModelWithMeetingSideEffectProtocol
    reapply_meetings(
        portfolio=action.portfolio,
        securities=[action.get_affected_security()],
        tracing_number=action.uuid,
        actor=ActorChoice.ANOTHER_ACTION_SIDE_EFFECT,
        start_date=action.get_reapply_date(),
    )


def reapply_meetings(portfolio, securities: List, tracing_number, actor, start_date):
    reapply_capital_raise_and_capital_raise_registration_meetings(
        portfolio=portfolio,
        securities=securities,
        start_date=start_date,
        tracing_number=tracing_number,
        actor=actor,
    )
    reapply_dps_meetings(
        portfolio=portfolio,
        securities=securities,
        start_date=start_date,
        tracing_number=tracing_number,
        actor=actor,
    )


def reapply_capital_raise_and_capital_raise_registration_meetings(
    portfolio,
    securities,
    start_date,
    tracing_number,
    actor=ActorChoice.DDN_IMPORTER,
):
    appliers_kwargs = {
        'portfolio': portfolio,
        'securities': securities,
        'tracing_number': tracing_number,
        'actor': actor,
        'start_date': start_date,
    }

    CapitalRaise.objects.filter(
        portfolio=portfolio,
        datetime__gte=start_date,
        security__in=securities,
    ).delete()
    CapitalRaiseRegistration.objects.filter(
        portfolio=portfolio,
        datetime__gte=start_date,
        security__in=securities,
    ).delete()

    CapitalRaiseApplier(**appliers_kwargs).apply()
    CapitalRaiseRegistrationApplier(**appliers_kwargs).apply()


def reapply_dps_meetings(
    portfolio,
    securities,
    start_date,
    tracing_number,
    actor=ActorChoice.DDN_IMPORTER,
):
    appliers_kwargs = {
        'portfolio': portfolio,
        'securities': securities,
        'tracing_number': tracing_number,
        'actor': actor,
        'start_date': start_date,
    }

    DPS.objects.filter(
        portfolio=portfolio,
        datetime__gte=start_date,
        security__in=securities,
    ).delete()

    DPSApplier(**appliers_kwargs).apply()
