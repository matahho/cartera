import datetime

from django.conf import settings
from django.db import models
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy as _lazy

from actions.dps.exceptions import DPSAlreadyExistsError
from actions.mixins import ReceivableCausalActionMixin
from actions.models import BaseAction, ActionTypeChoice
from notifications.models import PortfolioNotification
from receivables.models import Receivable, ReceivableTypeChoice
from securities.models import SecurityAggregation


class DPS(BaseAction, ReceivableCausalActionMixin):
    DPS_DEFAULT_PAYDAY_IN_DAYS = 4 * 30
    dividend_per_share = models.FloatField(_lazy('Dividend Per Share'))
    security = models.ForeignKey('securities.Security', on_delete=models.PROTECT)
    payday = models.DateField(
        _lazy('Payday'),
        null=True,
        blank=True,
    )
    share_count = models.IntegerField(_lazy('Owned Shares Count'))

    def get_total_amount(self):
        return self.dividend_per_share * self.share_count

    def _set_type(self):
        self.action_type = ActionTypeChoice.DPS

    def _apply_changes(self):
        Receivable.objects.create(
            type=ReceivableTypeChoice.dps,
            portfolio=self.portfolio,
            causal_action=self,
            security=self.security,
            datetime=self.datetime,
            forecasted_payday=self.payday,
        )

    def notify_user_of_event_publisher_created_action(self):
        content = _(
            'Earned {total} Rials from dividend profit of {name} security for holding {share_count} of shares for a '
            'profit of {dividend} Rials per share.'
        ).format(
            total='{:,}'.format(int(self.get_total_amount())),
            name=str(self.security),
            share_count='{:,}'.format(self.share_count),
            dividend='{:,}'.format(int(self.dividend_per_share)),
        )

        PortfolioNotification.objects.create(
            portfolio_id=self.portfolio.id,
            content=content,
        )

    class Meta:
        verbose_name_plural = 'DPS'

    def __str__(self):
        return f'DPS of security {self.security} for portfolio {self.portfolio}'

    def get_dynamic_share_count(self):
        return SecurityAggregation.get_total_tradable_shares_count_for_a_datetime(
            self.security,
            {'datetime__lt': self.datetime, 'portfolio_id': self.portfolio_id},
        )

    def clean(self):
        if type(self.datetime) is str:
            date = datetime.datetime.strptime(
                self.datetime, settings.DATE_STR_FORMAT
            ).date()
        else:
            date = self.datetime.date()
        if DPS.objects.filter(
            portfolio=self.portfolio, datetime__date=date, security=self.security
        ).exists():
            raise DPSAlreadyExistsError
