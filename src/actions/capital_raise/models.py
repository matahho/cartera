import math
from decimal import Decimal

from django.db import models
from django.db.models import Q, Sum
from django.utils.translation import gettext_lazy as _

from actions.models import BaseAction, ActionTypeChoice
from securities.models import SecurityChange


class CapitalRaise(BaseAction):
    capital_before_raise = models.FloatField(
        _('Capital Before Raise'),
    )
    market_cap_before_raise = models.FloatField(
        _('Market Cap Before Raise'),
    )
    owned_share_count_before_raise = models.FloatField(
        _('Owned Share Count Before Raise'),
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
        issued_stock_right_count = self.get_issued_stocks_right_volume()
        if issued_stock_right_count > 0:
            SecurityChange.objects.create(
                security=self.stock_right_security,
                portfolio=self.portfolio,
                volume_change=issued_stock_right_count,
                datetime=self.datetime,
                action=self,
            )

    def _issue_bonus_shares(self):
        issued_bonus_share_volume = self.get_issued_bonus_share_volume()
        if issued_bonus_share_volume > 0:
            SecurityChange.objects.create(
                security=self.security,
                portfolio=self.portfolio,
                volume_change=issued_bonus_share_volume,
                is_tradable=False,
                datetime=self.datetime,
                action=self,
            )

    def _set_type(self):
        self.action_type = ActionTypeChoice.CAPITAL_RAISE

    def get_external_capital_raise_rate(self) -> Decimal:
        return Decimal(self.outsiders_equity_amount / self.capital_before_raise)

    def get_internal_capital_raise_rate(self) -> Decimal:
        return Decimal(
            (
                self.accumulated_profit_amount
                + self.retained_earnings_amount
                + self.revaluation_amount
                + self.share_premium_amount
            )
            / self.capital_before_raise
        )

    def get_issued_stocks_right_volume(self):
        return math.floor(
            int(self.owned_share_count_before_raise)
            * self.get_external_capital_raise_rate()
        )

    def get_issued_bonus_share_volume(self):
        return math.floor(
            int(self.owned_share_count_before_raise)
            * self.get_internal_capital_raise_rate()
        )

    def get_dynamic_issued_stocks_right_volume(self):
        owned_share_count_before_raise = int(
            SecurityChange.objects.filter(
                security=self.security,
                portfolio=self.portfolio,
                datetime__lt=self.datetime,
            )
            .aggregate(total=Sum('volume_change'))
            .get('total')
            or 0
        )
        return math.floor(
            owned_share_count_before_raise * self.get_external_capital_raise_rate()
        )

    def get_dynamic_issued_bonus_share_volume(self):
        owned_share_count_before_raise = int(
            SecurityChange.objects.filter(
                security=self.security,
                portfolio=self.portfolio,
                datetime__lt=self.datetime,
            )
            .aggregate(total=Sum('volume_change'))
            .get('total')
            or 0
        )

        return math.floor(
            owned_share_count_before_raise * self.get_internal_capital_raise_rate()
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


class CapitalRaiseRegistration(BaseAction):
    security = models.ForeignKey(
        to='securities.Security',
        on_delete=models.PROTECT,
        verbose_name=_('Security'),
        related_name='capital_raise_registrations',
    )
    registered_bonus_share_counts = models.IntegerField(
        _('registered_bonus_share_counts'),
    )

    def _set_type(self):
        self.action_type = ActionTypeChoice.CAPITAL_RAISE_REGISTRATION

    def __str__(self):
        return f'Capital Raise Registration of security {self.security} for portfolio {self.portfolio}'

    def _apply_changes(self):
        SecurityChange.objects.create(
            security=self.security,
            volume_change=self.registered_bonus_share_counts * -1,
            portfolio=self.portfolio,
            datetime=self.datetime,
            action=self,
            is_tradable=False,
        )
        SecurityChange.objects.create(
            security=self.security,
            volume_change=self.registered_bonus_share_counts,
            portfolio=self.portfolio,
            datetime=self.datetime,
            action=self,
            is_tradable=True,
        )
