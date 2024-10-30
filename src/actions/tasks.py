from django.conf import settings
from django.db import transaction

from core.celery_config import app


@app.task(
    name='reapply_meetings_task',
    routing_key=settings.ACTIONS_ROUTING_KEY,
)
def reapply_meetings_task(action_caused_side_effect_id):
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
    from actions.models import BaseAction, ActorChoice

    action = BaseAction.objects.get(
        id=action_caused_side_effect_id
    ).get_subclass_related_instance()

    if not (
        isinstance(action, BaseAction)
        and isinstance(action, ActionModelWithMeetingSideEffectMixin)
    ):
        raise NotWithMeetingSideEffectActionError

    action: ActionModelWithMeetingSideEffectProtocol

    appliers_kwargs = {
        'portfolio': action.portfolio,
        'securities': [action.get_affected_security()],
        'tracing_number': action.uuid,
        'actor': ActorChoice.ANOTHER_ACTION_SIDE_EFFECT,
        'start_date': action.datetime.date(),
    }
    ordered_appliers = [
        CapitalRaiseApplier(**appliers_kwargs),
        CapitalRaiseRegistrationApplier(**appliers_kwargs),
        DPSApplier(**appliers_kwargs),
    ]
    with transaction.atomic():
        DPS.objects.filter(
            portfolio=action.portfolio,
            datetime__gte=action.datetime,
            security=action.get_affected_security(),
        ).delete()
        CapitalRaise.objects.filter(
            portfolio=action.portfolio,
            datetime__gte=action.datetime,
            security=action.get_affected_security(),
        ).delete()
        CapitalRaiseRegistration.objects.filter(
            portfolio=action.portfolio,
            datetime__gte=action.datetime,
            security=action.get_affected_security(),
        ).delete()

        for meeting_applier in ordered_appliers:
            meeting_applier.apply()
