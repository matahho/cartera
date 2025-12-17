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


def reapply_meetings_side_effect(action):
    if not (
        isinstance(action, BaseAction)
        and isinstance(action, ActionModelWithMeetingSideEffectMixin)
    ):
        raise NotWithMeetingSideEffectActionError

    action: ActionModelWithMeetingSideEffectProtocol
    reapply_meetings(
        portfolio=action.portfolio,
        security=action.get_affected_security(),
        tracing_number=action.uuid,
        actor=ActorChoice.ANOTHER_ACTION_SIDE_EFFECT,
        start_date=action.datetime.date(),
    )


def reapply_meetings(portfolio, security, tracing_number, actor, start_date):
    appliers_kwargs = {
        'portfolio': portfolio,
        'securities': [security],
        'tracing_number': tracing_number,
        'actor': actor,
        'start_date': start_date,
    }

    ordered_appliers = [
        CapitalRaiseApplier(**appliers_kwargs),
        CapitalRaiseRegistrationApplier(**appliers_kwargs),
        DPSApplier(**appliers_kwargs),
    ]
    DPS.objects.filter(
        portfolio=portfolio,
        datetime__gte=start_date,
        security=security,
    ).delete()
    CapitalRaise.objects.filter(
        portfolio=portfolio,
        datetime__gte=start_date,
        security=security,
    ).delete()

    CapitalRaiseRegistration.objects.filter(
        portfolio=portfolio,
        datetime__gte=start_date,
        security=security,
    ).delete()

    for meeting_applier in ordered_appliers:
        meeting_applier.apply()
