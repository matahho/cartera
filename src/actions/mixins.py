from typing import Protocol

from django.db import transaction, models
from django.utils.translation import gettext_lazy as _
from rest_framework.mixins import DestroyModelMixin

from actions.models import ActorChoice
from securities.models.security import SecurityTypeChoices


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
    def datetime(self) -> 'datetime.datetime':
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


class PortfolioAndSecurityTypeDeNormalizationActionMixin(models.Model):
    re_portfolio = models.ForeignKey(
        to='portfolios.Portfolio',
        verbose_name=_('Portfolio'),
        on_delete=models.CASCADE,
        related_name='+',
    )
    security_type = models.CharField(
        _('Security Type'),
        choices=SecurityTypeChoices.choices,
        max_length=30,
        db_index=True,
    )

    def save(self, *args, **kwargs):
        self.re_portfolio = self.portfolio
        self.security_type = self.security.security_type
        super().save(*args, **kwargs)

    class Meta:
        abstract = True


class CashbackMixin(models.Model):
    cashback_amount = models.PositiveBigIntegerField(
        verbose_name=_('Cashback Amount'), default=0
    )

    class Meta:
        abstract = True
