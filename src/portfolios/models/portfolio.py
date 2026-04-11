import datetime
import logging
import uuid
import zoneinfo

from django.db import models
from django.db.models.functions import Lower
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel

from accounts.models import User
from actions.models import BaseAction

from brokers.default_broker import get_default_broker
from brokers.models import Broker

logger = logging.getLogger('django')


def _get_default_broker_pk():
    return get_default_broker().pk


class PortfolioStatusChoice(models.TextChoices):
    ACTIVE = ('active', 'Active')
    INACTIVE = ('inactive', 'Inactive')
    CHECKOUT_IN_PROGRESS = ('checkout_in_progress', 'Checkout in Progress')


class Portfolio(TimeStampedModel):
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, db_index=True)
    name = models.CharField(max_length=256, verbose_name=_('Portfolio Name'))
    status = models.CharField(
        max_length=20,
        choices=PortfolioStatusChoice.choices,
        default=PortfolioStatusChoice.ACTIVE,
    )
    portfolio_manager = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='+',
        to_field='enigma_id',
        verbose_name=_('Portfolio Manager'),
    )
    bourse_code = models.CharField(
        max_length=100,
        null=True,
        blank=True,
    )
    last_action_deletion_datetime = models.DateTimeField(
        _('Last Action Deletion datetime'), null=True, blank=True
    )
    users = models.ManyToManyField(
        User,
        through='PortfolioAccess',
        related_name='portfolios',
        verbose_name=_('Users'),
    )

    default_broker = models.ForeignKey(
        to=Broker,
        on_delete=models.PROTECT,
        verbose_name=_('Default Portfolio Broker'),
        default=_get_default_broker_pk,
    )

    def get_min_rehydration_datetime(self):
        latest_action = (
            BaseAction.objects.filter(portfolio=self).order_by('-modified').first()
        )
        if latest_action:
            min_rehydration_datetime = latest_action.modified
        else:
            min_rehydration_datetime = datetime.datetime(
                1990, 1, 1, 0, 0, 0, tzinfo=zoneinfo.ZoneInfo('Asia/Tehran')
            )

        last_deletion_time = self.last_action_deletion_datetime
        if last_deletion_time:
            min_rehydration_datetime = max(
                [min_rehydration_datetime, last_deletion_time]
            )
        return min_rehydration_datetime

    def __str__(self):
        return self.name

    class Meta:
        ordering = [
            '-created',
        ]
        constraints = [
            models.UniqueConstraint(
                Lower('name'),
                'portfolio_manager',
                name='portfolio_manager_name_unique_together',
                violation_error_message=_('Portfolio with this name already exists.'),
            )
        ]


class PortfolioAccess(models.Model):
    portfolio = models.ForeignKey(
        Portfolio, on_delete=models.CASCADE, related_name='user_accesses'
    )
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='portfolio_accesses'
    )
    has_view_access = models.BooleanField(_('Has View Access'), default=True)
    has_edit_access = models.BooleanField(_('Has Edit Access'), default=False)

    class Meta:
        unique_together = ('portfolio', 'user')

    def __str__(self):
        return f'{self.user} - {self.portfolio} - view: {self.has_view_access} - edit: {self.has_edit_access}'
