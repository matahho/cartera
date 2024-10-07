from datetime import datetime

from django.db import models
from django.db.models import Sum, Max
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel

from securities.exceptions import NotStockRightSecurityError
from securities.models import SecurityChange
from securities.models.security import OPTION_TYPES, SecurityTypeChoices
from securities.utils import get_original_security_of_a_stock_right


class SecurityAggregation(TimeStampedModel):
    portfolio = models.ForeignKey(
        to='portfolios.Portfolio',
        verbose_name=_('Portfolio'),
        on_delete=models.CASCADE,
        related_name='security_aggregations',
    )
    security = models.ForeignKey(
        to='securities.Security',
        verbose_name=_('Security'),
        related_name='+',
        on_delete=models.PROTECT,
    )
    total_tradable_volume = models.IntegerField(_('Total Tradable Volume'))
    total_non_tradable_volume = models.IntegerField(_('Total non Tradable Volume'))

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['portfolio', 'security'],
                name='portfolio_security_unique_constraint',
            )
        ]

    @property
    def total_volume(self):
        return self.total_tradable_volume + self.total_non_tradable_volume

    @staticmethod
    def get_total_tradable_shares_count_for_a_datetime(security, filter_kwargs):
        return SecurityAggregation.get_total_shares_count_of_a_security(
            security, filter_kwargs
        ) - SecurityAggregation.get_total_non_tradable_shares_count_for_a_datetime(
            security, filter_kwargs
        )

    @staticmethod
    def get_total_non_tradable_shares_count_for_a_datetime(security, filter_kwargs):
        from actions.capital_raise.models import CapitalRaise, CapitalRaiseRegistration

        last_registrations_datetime = (
            CapitalRaiseRegistration.objects.filter(
                security=security, **filter_kwargs
            ).aggregate(last_datetime=Max('datetime'))['last_datetime']
            or datetime.min
        )

        total = (
            SecurityChange.objects.filter(
                security=security,
                is_tradable=False,
                datetime__gte=last_registrations_datetime,
                **filter_kwargs
            ).aggregate(total=Sum('volume_change'))['total']
            or 0
        )
        unregistered_capital_raises = CapitalRaise.objects.filter(
            security=security,
            datetime__gte=last_registrations_datetime,
            **filter_kwargs
        )
        for item in unregistered_capital_raises:
            total += item.get_dynamic_issued_bonus_share_volume()
        return total

    @staticmethod
    def get_total_shares_count_of_a_security(security, filter_kwargs):
        from actions.capital_raise.models import CapitalRaise

        if security.security_type == SecurityTypeChoices.STOCK_RIGHT:
            return SecurityAggregation._get_total_shares_count_of_stock_right_security(
                security, filter_kwargs
            )
        total = 0
        last_capital_raise_datetime = datetime.min
        capital_raises = CapitalRaise.objects.filter(security=security, **filter_kwargs)
        for item in capital_raises:
            interval_change = (
                SecurityChange.objects.filter(
                    security=security, **filter_kwargs
                ).filter(
                    datetime__lte=item.datetime,
                    datetime__gte=last_capital_raise_datetime,
                )
            ).aggregate(total=Sum('volume_change'))['total'] or 0
            total += interval_change
            total *= 1 + item.get_internal_capital_raise_rate()
            total = int(total)
            last_capital_raise_datetime = item.datetime
        most_recent_changes = (
            SecurityChange.objects.filter(security=security, **filter_kwargs).filter(
                datetime__gt=last_capital_raise_datetime,
            )
        ).aggregate(total=Sum('volume_change'))['total'] or 0
        total += most_recent_changes

        return total

    @staticmethod
    def _get_total_shares_count_of_stock_right_security(stock_right, filter_kwargs):
        from actions.capital_raise.models import CapitalRaise

        if stock_right.security_type != SecurityTypeChoices.STOCK_RIGHT:
            raise NotStockRightSecurityError
        total = (
            SecurityChange.objects.filter(security=stock_right, **filter_kwargs)
        ).aggregate(total=Sum('volume_change'))['total'] or 0
        original_security = get_original_security_of_a_stock_right(stock_right)
        capital_raises = CapitalRaise.objects.filter(
            security=original_security, **filter_kwargs
        )
        for item in capital_raises:
            total += item.get_dynamic_issued_stocks_right_volume()
            total = int(total)
        return total

    @staticmethod
    def get_traded_stocks_for_a_datetime(
        datetime, filter_kwargs, include_sold
    ) -> dict[str, int]:
        from actions.capital_raise.models import CapitalRaise

        owned_stocks = (
            SecurityChange.objects.filter(datetime__lte=datetime, **filter_kwargs)
            .exclude(security__security_type__in=OPTION_TYPES)
            .values('security__enigma_id')
            .order_by('security__enigma_id')
            .annotate(total_volume=Sum('volume_change'))
        )
        stocks_dict = {}
        for item in owned_stocks:
            stocks_dict[item['security__enigma_id']] = item['total_volume']
        capital_raises = CapitalRaise.objects.filter(
            datetime__lte=datetime, **filter_kwargs
        ).select_related('security')
        for item in capital_raises:
            stocks_dict[item.security.enigma_id] = (
                stocks_dict.get(item.security.enigma_id, 0)
                + item.get_dynamic_issued_bonus_share_volume()
            )
            if item.stock_right_security:
                stocks_dict[item.stock_right_security.enigma_id] = (
                    stocks_dict.get(item.stock_right_security.enigma_id, 0)
                    + item.get_dynamic_issued_stocks_right_volume()
                )
        if include_sold:
            return stocks_dict
        return {k: volume for k, volume in stocks_dict.items() if volume != 0}
