from django.db import models
from django.db.models import Sum
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel

from balance.models import BalanceChange


class PortfolioStatistics(TimeStampedModel):
    INITIAL_NAV_PER_UNIT = 10000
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
    total_nav = models.BigIntegerField(
        verbose_name=_('Total NAV'),
    )
    total_nav_minus_commission = models.BigIntegerField(
        verbose_name=_('Total NAV minus commission'),
    )
    aum = models.BigIntegerField(
        verbose_name=_('Asset Under Management'),
    )
    aum_minus_commission = models.BigIntegerField(
        verbose_name=_('Asset Under Management minus commission'),
    )
    value_of_stocks = models.BigIntegerField(
        verbose_name=_('Value of Stocks'), null=True
    )
    value_of_stocks_minus_commission = models.BigIntegerField(
        _('Value of Stocks Minus Commission'), null=True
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
    fiscal_year_gain = models.FloatField(verbose_name=_('Fiscal Year Gain'), null=True)
    fiscal_year_twrr = models.FloatField(verbose_name=_('Fiscal Year TWRR'), null=True)
    fiscal_year_mwrr = models.FloatField(verbose_name=_('Fiscal Year MWRR'), null=True)
    value_of_receivables = models.FloatField(_('Value of Receivables'))
    average_capital = models.BigIntegerField(
        verbose_name=_('Average Capital'), null=True
    )

    @property
    def balance(self):
        return (
            BalanceChange.objects.filter(
                portfolio=self.portfolio, datetime__date__lte=self.date
            ).aggregate(Sum('change_amount'))['change_amount__sum']
            or 0
        )

    @property
    def value_of_securities(self) -> int:
        return int((self.value_of_derivatives or 0) + (self.value_of_stocks or 0))

    @property
    def value_of_securities_minus_commission(self):
        return int(
            (self.value_of_derivatives or 0)
            + (self.value_of_stocks_minus_commission or 0)
        )

    class Meta:
        verbose_name_plural = 'Portfolio Statistics'
        ordering = ['date']
        constraints = (
            models.UniqueConstraint(
                fields=['portfolio', 'date'],
                name='portfolio_per_date_unique_constraint',
            ),
        )

    @staticmethod
    def get_dummy_object(portfolio, date):
        return PortfolioStatistics(
            portfolio=portfolio,
            date=date,
            units=0,
            total_nav=0,
            total_nav_minus_commission=0,
            aum=0,
            aum_minus_commission=0,
            value_of_stocks=0,
            value_of_derivatives=0,
            twrr=0,
            mwrr=0,
            monthly_mwrr=0,
            monthly_twrr=0,
            annual_mwrr=0,
            annual_twrr=0,
            daily_twrr=0,
            daily_mwrr=0,
            gain=0,
            daily_gain=0,
            monthly_gain=0,
            annual_gain=0,
            value_of_receivables=0,
            value_of_stocks_minus_commission=0,
            fiscal_year_gain=0,
            fiscal_year_twrr=0,
            fiscal_year_mwrr=0,
        )
