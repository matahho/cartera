from django.db import models, transaction
from django.utils.translation import gettext_lazy as _

from actions.mixins import ActionModelWithMeetingSideEffectMixin
from actions.models import BaseAction, ActionTypeChoice, ActorChoice
from actions.underwrites.models import UnderwriteConversion
from actions.underwrites.utils import (
    create_underwrite_conversion_for_respective_portfolios,
)
from securities.utils import is_underwrite_security
from balance.models import BalanceChange
from portfolios.models import Portfolio
from securities.models import Security, SecurityChange
from securities.models.underwrite_details import UnderwriteDetails


class Buy(BaseAction, ActionModelWithMeetingSideEffectMixin):
    volume = models.PositiveBigIntegerField(verbose_name=_('Volume'))
    total_value = models.PositiveBigIntegerField(verbose_name=_('Total Value'))
    inoperative_price = models.PositiveBigIntegerField(
        verbose_name=_('Inoperative Price Per Share')
    )
    security = models.ForeignKey(
        Security,
        on_delete=models.PROTECT,
        related_name='buys',
    )

    def _apply_changes(self):
        BalanceChange.objects.create(
            portfolio=self.portfolio,
            change_amount=-self.total_value,
            datetime=self.datetime,
            action=self,
        )
        SecurityChange.objects.create(
            portfolio=self.portfolio,
            security=self.security,
            volume_change=self.volume,
            is_tradable=True,
            datetime=self.datetime,
            action=self,
        )

    def _set_type(self):
        self.action_type = ActionTypeChoice.BUY

    def get_affected_security(self):
        return self.security

    def save(self, *args, **kwargs):
        with transaction.atomic():
            super().save(*args, **kwargs)
            self.reapply_underwrites()

    def reapply_underwrites(self):
        if not is_underwrite_security(security=self.security):
            return

        underwrite_detail = UnderwriteDetails.objects.get(security=self.security)

        UnderwriteConversion.objects.filter(
            portfolio=self.portfolio, underwrite_security=self.security
        ).delete()

        create_underwrite_conversion_for_respective_portfolios(
            underwrite_detail=underwrite_detail,
            tracing_number=self.uuid,
            actor=ActorChoice.ANOTHER_ACTION_SIDE_EFFECT,
            portfolio_qs=Portfolio.objects.filter(id=self.portfolio_id),
        )
