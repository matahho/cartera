import datetime
from typing import Protocol

from django.db import transaction
from rest_framework.mixins import DestroyModelMixin

from actions.models import ActorChoice


class BaseCashFlowAction:
    def get_net_cash_flow(self):
        raise NotImplementedError


class ReceivableCausalActionMixin:
    def get_total_amount(self):
        raise NotImplementedError


class ActionModelWithMeetingSideEffectMixin:
    def get_affected_security(self):
        raise NotImplementedError

    def get_reapply_date(self):
        return self.datetime.date()


class ActionModelWithMeetingSideEffectProtocol(Protocol):
    def get_affected_security(self):
        pass

    @property
    def portfolio(self):
        pass

    @property
    def uuid(self):
        pass

    @property
    def datetime(self) -> datetime.datetime:
        pass

    def get_reapply_date(self):
        return self.datetime.date()


class DestroyActionWithMeetingSideEffectModelMixin(DestroyModelMixin):
    def perform_destroy(self, instance: ActionModelWithMeetingSideEffectProtocol):
        from actions.reapply_meetings import reapply_meetings

        with transaction.atomic():
            instance.delete()
            reapply_meetings(
                portfolio=instance.portfolio,
                securities=[instance.get_affected_security()],
                actor=ActorChoice.ANOTHER_ACTION_SIDE_EFFECT,
                tracing_number=instance.uuid,
                start_date=instance.get_reapply_date(),
            )
