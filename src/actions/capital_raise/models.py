import datetime
import math
from decimal import Decimal

from django.conf import settings
from django.db import models, transaction
from django.db.models import Q
from django.db.models.signals import post_delete
from django.dispatch import receiver
from django.utils.translation import gettext_lazy as _

from actions.capital_raise.exceptions import (
    CapitalRaiseAlreadyExistsError,
    CapitalRaiseRegistrationAlreadyExistsError,
)
from actions.models import BaseAction, ActionTypeChoice, ActorChoice
from notifications.models import PortfolioNotification
from securities.models import SecurityAggregation, SecurityChange
from securities.tasks import update_security_aggregation_task


class CapitalRaise(BaseAction):
    capital_before_raise = models.FloatField(
        _('Capital Before Raise'),
    )
    market_cap_before_raise = models.FloatField(
        _('Market Cap Before Raise'),
    )
    owned_shares_count_before_raise = models.IntegerField(
        _('Owned shares count before raise')
    )
    outsiders_equity_amount = models.FloatField(_('Outsider\'s Equity'), default=0)
    share_premium_amount = models.FloatField(_('Share Premium'), default=0)
    accumulated_profit_amount = models.FloatField(_('Accumulated Profit'), default=0)
    retained_earnings_amount = models.FloatField(_('Retained Earning'), default=0)
    revaluation_amount = models.FloatField(_('Revaluation'), default=0)
    security = models.ForeignKey(
        to='securities.Security',
        on_delete=models.PROTECT,
        verbose_name=_('Security'),
        related_name='capital_raises',
    )
    stock_right_security = models.ForeignKey(
        to='securities.Security',
        on_delete=models.PROTECT,
        verbose_name=_('Stock Right Security'),
        related_name='+',
        null=True,
        blank=True,
    )

    def _apply_changes(self):
        self._issue_stock_rights()
        self._issue_bonus_shares()

    def _issue_stock_rights(self):
        issued_stock_right_count = self.get_dynamic_issued_stocks_right_volume()
        if issued_stock_right_count > 0:
            SecurityChange.objects.create(
                security=self.stock_right_security,
                portfolio=self.portfolio,
                volume_change=issued_stock_right_count,
                datetime=self.datetime,
                action=self,
            )

    def _issue_bonus_shares(self):
        issued_bonus_share_volume = self.get_dynamic_issued_bonus_share_volume()
        if issued_bonus_share_volume > 0:
            SecurityChange.objects.create(
                security=self.security,
                portfolio=self.portfolio,
                volume_change=issued_bonus_share_volume,
                is_tradable=False,
                datetime=self.datetime,
                action=self,
            )

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.actor is not ActorChoice.DDN_IMPORTER:
            transaction.on_commit(
                lambda: update_security_aggregation_task.delay(
                    self.portfolio.id, self.security.id
                )
            )
            if self.stock_right_security:
                transaction.on_commit(
                    lambda: update_security_aggregation_task.delay(
                        self.portfolio.id, self.stock_right_security.id
                    )
                )

    def _set_type(self):
        self.action_type = ActionTypeChoice.CAPITAL_RAISE

    def get_external_capital_raise_rate(self) -> Decimal:
        return Decimal(str(self.outsiders_equity_amount)) / Decimal(
            str(self.capital_before_raise)
        )

    def get_internal_capital_raise_rate(self) -> Decimal:
        return Decimal(
            str(
                (
                    self.accumulated_profit_amount
                    + self.retained_earnings_amount
                    + self.revaluation_amount
                    + self.share_premium_amount
                )
            )
        ) / Decimal(str(self.capital_before_raise))

    def get_dynamic_issued_stocks_right_volume(self):
        return math.floor(
            self.owned_shares_count_before_raise
            * self.get_external_capital_raise_rate()
        )

    def get_dynamic_issued_bonus_share_volume(self):
        return math.floor(
            self.owned_shares_count_before_raise
            * self.get_internal_capital_raise_rate()
        )

    def get_dynamic_owned_shares_count_before_raise(self):
        return SecurityAggregation.get_total_shares_count_of_a_security(
            security=self.security,
            filter_kwargs={
                'portfolio': self.portfolio,
                'datetime__lt': self.datetime,
            },
        )

    def notify_user_of_event_publisher_created_action(self):
        if (
            self.get_dynamic_issued_stocks_right_volume() == 0
            and self.get_dynamic_issued_bonus_share_volume() == 0
        ):
            content = _(
                'Capital raise of security {name} but in this capital raise no bonus'
                ' share or stock right issued due to having less than minimum threshold share count'
            ).format(name=str(self.security))
        stock_right_description = (
            _('{volume} number of {name} as stock right security').format(
                volume='{:,}'.format(
                    int(self.get_dynamic_issued_stocks_right_volume())
                ),
                name=str(self.stock_right_security),
            )
            if self.get_dynamic_issued_stocks_right_volume() > 0
            else ''
        )
        bonus_share_description = (
            _('{volume} number of {name} as bonus shares').format(
                volume='{:,}'.format(int(self.get_dynamic_issued_bonus_share_volume())),
                name=str(self.security),
            )
            if self.get_dynamic_issued_bonus_share_volume() > 0
            else ''
        )
        description = []
        if stock_right_description:
            description.append(stock_right_description)
        if bonus_share_description:
            description.append(bonus_share_description)
        content = _('Earned ') + _(' and ').join(description)

        PortfolioNotification.objects.create(
            portfolio_id=self.portfolio.id,
            content=content,
        )

    class Meta:
        constraints = (
            models.CheckConstraint(
                check=~(
                    Q(outsiders_equity_amount__gt=0)
                    & Q(stock_right_security__isnull=True)
                ),
                name='stock_right_not_none_constraint',
            ),
            models.CheckConstraint(
                check=Q(capital_before_raise__gt=0),
                name='capital_before_raise_not_zero_constraint',
            ),
            models.CheckConstraint(
                check=Q(market_cap_before_raise__gt=0),
                name='market_cap_before_raise_not_zero_constraint',
            ),
            models.CheckConstraint(
                check=~(
                    Q(outsiders_equity_amount__lt=0)
                    | Q(share_premium_amount__lt=0)
                    | Q(accumulated_profit_amount__lt=0)
                    | Q(retained_earnings_amount__lt=0)
                    | Q(revaluation_amount__lt=0)
                ),
                name='positive_capital_raise_constraint',
            ),
        )

    def __str__(self):
        return (
            f'Capital Raise of security {self.security} for portfolio {self.portfolio}'
        )

    def clean(self):
        if type(self.datetime) is str:
            date = datetime.datetime.strptime(
                self.datetime, settings.DATE_STR_FORMAT
            ).date()
        else:
            date = self.datetime.date()
        if CapitalRaise.objects.filter(
            portfolio=self.portfolio, datetime__date=date, security=self.security
        ).exists():
            raise CapitalRaiseAlreadyExistsError


class CapitalRaiseRegistration(BaseAction):
    security = models.ForeignKey(
        to='securities.Security',
        on_delete=models.PROTECT,
        verbose_name=_('Security'),
        related_name='capital_raise_registrations',
    )
    registered_bonus_shares_count = models.IntegerField(_('Registered Shares Count'))

    def _set_type(self):
        self.action_type = ActionTypeChoice.CAPITAL_RAISE_REGISTRATION

    def get_registered_bonus_shares_count(self):
        return SecurityAggregation.get_total_non_tradable_shares_count_for_a_datetime(
            security=self.security,
            filter_kwargs={
                'portfolio': self.portfolio,
                'datetime__lt': self.datetime,
            },
        )

    def __str__(self):
        return f'Capital Raise Registration of security {self.security} for portfolio {self.portfolio}'

    def _apply_changes(self):
        SecurityChange.objects.create(
            security=self.security,
            datetime=self.datetime,
            action=self,
            volume_change=self.registered_bonus_shares_count,
            is_tradable=True,
            portfolio=self.portfolio,
        )
        SecurityChange.objects.create(
            security=self.security,
            datetime=self.datetime,
            action=self,
            volume_change=self.registered_bonus_shares_count * -1,
            is_tradable=False,
            portfolio=self.portfolio,
        )

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.actor is not ActorChoice.DDN_IMPORTER:
            transaction.on_commit(
                lambda: update_security_aggregation_task.delay(
                    self.portfolio.id, self.security.id
                )
            )

    def clean(self):
        if type(self.datetime) is str:
            date = datetime.datetime.strptime(
                self.datetime, settings.DATE_STR_FORMAT
            ).date()
        else:
            date = self.datetime.date()
        if CapitalRaiseRegistration.objects.filter(
            portfolio=self.portfolio, datetime__date=date, security=self.security
        ).exists():
            raise CapitalRaiseRegistrationAlreadyExistsError

    def notify_user_of_event_publisher_created_action(self):
        content = _(
            'Total volume of {share_count} made tradable by registration of capital raise of security {security}'
        ).format(
            share_count=self.registered_bonus_shares_count,
            security=str(self.security),
        )

        PortfolioNotification.objects.create(
            portfolio_id=self.portfolio.id,
            content=content,
        )


@receiver(post_delete, sender=CapitalRaise)
def update_security_aggregation_after_capital_raise_deletion(
    sender, instance: CapitalRaise, **kwargs
):
    """
    DISCLAIMER :(
     Unfortunately we have to use this signal in order to update security aggregations if a security is deleted in
     case of cascade deletion of an action.
     delete() method is not called in that case, and we use this signal to apply the logic.
     related issue ticket: https://code.djangoproject.com/ticket/12034
    """
    update_security_aggregation_task.delay(instance.portfolio.id, instance.security.id)


@receiver(post_delete, sender=CapitalRaiseRegistration)
def update_security_aggregation_after_capital_raise_registration_deletion(
    sender, instance: CapitalRaiseRegistration, **kwargs
):
    """
    DISCLAIMER :(
     Unfortunately we have to use this signal in order to update security aggregations if a security is deleted in
     case of cascade deletion of an action.
     delete() method is not called in that case, and we use this signal to apply the logic.
     related issue ticket: https://code.djangoproject.com/ticket/12034
    """
    update_security_aggregation_task.delay(instance.portfolio.id, instance.security.id)
