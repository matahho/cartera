from django.db import models
from django.db.models import Sum
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel
from django.utils import timezone
from balance.models import BalanceChange


class PortfolioStatistics(TimeStampedModel):
    portfolio = models.ForeignKey(
        'portfolios.Portfolio',
        verbose_name=_('Portfolio'),
        on_delete=models.CASCADE,
        related_name='statistics',
    )
    date = models.DateField(
        verbose_name=_('Date'),
    )
    units = models.FloatField(
        verbose_name=_('Units'),
    )
    nav_per_unit = models.FloatField(
        verbose_name=_('NAV Per Unit'),
    )
    total_nav = models.BigIntegerField(
        verbose_name=_('Total NAV'),
    )
    aum = models.BigIntegerField(
        verbose_name=_('Asset Under Management'),
    )
    value_of_stocks = models.BigIntegerField(
        verbose_name=_('Value of Stocks'), null=True
    )
    value_of_derivatives = models.BigIntegerField(
        verbose_name=_('Value of Derivatives'), null=True
    )
    mwrr = models.FloatField(verbose_name=_('Money Weighted Return Rate'), null=True)
    twrr = models.FloatField(verbose_name=_('Time Weighted Return Rate'), null=True)
    daily_twrr = models.FloatField(verbose_name=_('Daily TWRR'), null=True)
    daily_mwrr = models.FloatField(verbose_name=_('Daily MWRR'), null=True)
    monthly_mwrr = models.FloatField(verbose_name=_('Monthly MWRR'), null=True)
    monthly_twrr = models.FloatField(verbose_name=_('Monthly TWRR'), null=True)
    annual_mwrr = models.FloatField(verbose_name=_('Annual MWRR'), null=True)
    annual_twrr = models.FloatField(verbose_name=_('Annual TWRR'), null=True)
    gain = models.FloatField(verbose_name=_('Gain'), null=True)
    daily_gain = models.FloatField(verbose_name=_('Daily Gain'), null=True)
    monthly_gain = models.FloatField(verbose_name=_('Monthly Gain'), null=True)
    annual_gain = models.FloatField(verbose_name=_('Annual Gain'), null=True)
    value_of_receivables = models.FloatField(_('Value of Receivables'))

    @property
    def balance(self):
        return (
            BalanceChange.objects.filter(
                portfolio=self.portfolio, datetime__date__lte=self.date
            ).aggregate(Sum('change_amount'))['change_amount__sum']
            or 0
        )

    @property
    def total_nav_minus_commission(self):
        return self.total_nav - self.stocks_sale_commission

    @property
    def aum_minus_commission(self):
        return self.aum - self.stocks_sale_commission

    @property
    def stocks_sale_commission(self) -> int:
        from portfolios.preferences_utils import get_portfolio_preferences

        return int(
            (self.value_of_stocks or 0)
            * get_portfolio_preferences(
                portfolio=self.portfolio,
                date=timezone.now().date(),
            ).stock_sale_commission_rate
        )

    @property
    def value_of_securities(self) -> int:
        return (self.value_of_derivatives or 0) + (self.value_of_stocks or 0)

    class Meta:
        verbose_name_plural = 'Portfolio Statistics'
        ordering = ['date']
        constraints = (
            models.UniqueConstraint(
                fields=['portfolio', 'date'],
                name='portfolio_per_date_unique_constraint',
            ),
        )
