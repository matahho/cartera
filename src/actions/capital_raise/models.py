import datetime
import math
from decimal import Decimal

from django.conf import settings
from django.db import models
from django.db.models import Q
from django.utils.translation import gettext_lazy as _
from django.utils.translation import gettext

from actions.capital_raise.exceptions import (
    CapitalRaiseAlreadyExistsError,
    CapitalRaiseRegistrationAlreadyExistsError,
    CapitalRaiseWithInvalidCapitalBeforeRaiseError,
)
from actions.mixins import ActionModelWithMeetingSideEffectMixin
from actions.models import BaseAction, ActionTypeChoice
from notifications.utils import create_notifications_for_all_users_of_portfolio
from securities.models import SecurityChange
from securities.security_aggregation import SecurityAggregation


class CapitalRaise(ActionModelWithMeetingSideEffectMixin, BaseAction):
    capital_before_raise = models.FloatField(
        _('Capital Before Raise'),
    )
    market_cap_before_raise = models.FloatField(
        _('Market Cap Before Raise'),
    )
    owned_shares_count_before_raise = models.BigIntegerField(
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
    issued_stock_rights = models.BigIntegerField(verbose_name=_('Issued Stock Rights'))
    issued_bonus_shares = models.BigIntegerField(verbose_name=_('Issued Bonus Shares'))

    def _apply_changes(self):
        self._issue_stock_rights()
        self._issue_bonus_shares()

    def _issue_stock_rights(self):
        if self.issued_stock_rights > 0:
            SecurityChange.objects.create(
                security=self.stock_right_security,
                portfolio=self.portfolio,
                volume_change=self.issued_stock_rights,
                datetime=self.datetime,
                action=self,
            )

    def _issue_bonus_shares(self):
        if self.issued_bonus_shares > 0:
            SecurityChange.objects.create(
                security=self.security,
                portfolio=self.portfolio,
                volume_change=self.issued_bonus_shares,
                is_tradable=False,
                datetime=self.datetime,
                action=self,
            )

    def _set_type(self):
        self.action_type = ActionTypeChoice.CAPITAL_RAISE

    def get_external_capital_raise_rate(self) -> Decimal:
        return Decimal(str(self.outsiders_equity_amount / self.capital_before_raise))

    def get_reapply_date(self):
        return super().get_reapply_date() + datetime.timedelta(days=1)

    def get_internal_capital_raise_rate(self) -> Decimal:
        return Decimal(
            str(
                (
                    self.accumulated_profit_amount
                    + self.retained_earnings_amount
                    + self.revaluation_amount
                    + self.share_premium_amount
                )
                / self.capital_before_raise
            )
        )

    def _calculate_issued_stock_rights_from_inputs(self):
        return math.floor(
            self.owned_shares_count_before_raise
            * self.get_external_capital_raise_rate()
        )

    def get_affected_security(self):
        return self.security

    def _calculate_issued_bonus_shares_from_inputs(self):
        return math.floor(
            self.owned_shares_count_before_raise
            * self.get_internal_capital_raise_rate()
        )

    def notify_user_of_event_publisher_created_action(self):
        if self.issued_stock_rights == 0 and self.issued_bonus_shares == 0:
            content = gettext(
                'Capital raise of security {name} but in this capital raise no bonus'
                ' share or stock right issued due to having less than minimum threshold share count'
            ).format(name=str(self.security))
        stock_right_description = (
            gettext('{volume} number of {name} as stock right security').format(
                volume='{:,}'.format(int(self.issued_stock_rights)),
                name=str(self.stock_right_security),
            )
            if self.issued_stock_rights > 0
            else ''
        )
        bonus_share_description = (
            gettext('{volume} number of {name} as bonus shares').format(
                volume='{:,}'.format(int(self.issued_bonus_shares)),
                name=str(self.security),
            )
            if self.issued_bonus_shares > 0
            else ''
        )
        description = []
        if stock_right_description:
            description.append(stock_right_description)
        if bonus_share_description:
            description.append(bonus_share_description)
        content = gettext('Earned ') + gettext(' and ').join(description)

        create_notifications_for_all_users_of_portfolio(
            portfolio=self.portfolio,
            content=content,
        )

    class Meta:
        constraints = (
            models.CheckConstraint(
                condition=~(
                    Q(outsiders_equity_amount__gt=0)
                    & Q(stock_right_security__isnull=True)
                ),
                name='stock_right_not_none_constraint',
            ),
            models.CheckConstraint(
                condition=Q(capital_before_raise__gt=0),
                name='capital_before_raise_not_zero_constraint',
            ),
            models.CheckConstraint(
                condition=Q(market_cap_before_raise__gt=0),
                name='market_cap_before_raise_not_zero_constraint',
            ),
            models.CheckConstraint(
                condition=~(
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
        if self.capital_before_raise == 0:
            raise CapitalRaiseWithInvalidCapitalBeforeRaiseError()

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
        if not self.issued_bonus_shares:
            self.issued_bonus_shares = self._calculate_issued_bonus_shares_from_inputs()
        if not self.issued_stock_rights:
            self.issued_stock_rights = self._calculate_issued_stock_rights_from_inputs()

    def full_clean(self, *args, **kwargs):
        exclude = kwargs.get('exclude', [])
        exclude.extend(['issued_stock_rights', 'issued_bonus_shares'])
        kwargs.update({'exclude': exclude})
        return super().full_clean(*args, **kwargs)


class CapitalRaiseRegistration(BaseAction):
    security = models.ForeignKey(
        to='securities.Security',
        on_delete=models.PROTECT,
        verbose_name=_('Security'),
        related_name='capital_raise_registrations',
    )
    registered_bonus_shares_count = models.BigIntegerField(_('Registered Shares Count'))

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
            share_count='{:,}'.format(int(self.registered_bonus_shares_count)),
            security=str(self.security),
        )
        create_notifications_for_all_users_of_portfolio(
            portfolio=self.portfolio,
            content=content,
        )
