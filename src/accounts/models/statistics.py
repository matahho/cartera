from django.db import models
from django.utils.translation import gettext_lazy as _


class PortfolioManagerStatistics(models.Model):
    portfolio_manager = models.ForeignKey(
        to='accounts.User',
        on_delete=models.CASCADE,
    )
    total_nav = models.BigIntegerField(_('Total NAV'))
    total_nav_minus_commission = models.BigIntegerField(_('Total NAV minus commission'))
    aum = models.BigIntegerField(_('Asset Under Management'))
    aum_minus_commission = models.BigIntegerField(
        _('Asset Under Management minus commission')
    )
    balance = models.BigIntegerField(_('Balance'))
    value_of_stocks = models.BigIntegerField(
        verbose_name=_('Value of Stocks'), null=True
    )
    value_of_stocks_minus_commission = models.BigIntegerField(
        verbose_name=_('Value of Stocks Minus Commission'), null=True
    )
    value_of_derivatives = models.BigIntegerField(
        verbose_name=_('Value of Derivatives'), null=True
    )
    date = models.DateField()
    twrr = models.FloatField(null=True, blank=True)
    daily_twrr = models.FloatField(null=True, blank=True)
    monthly_twrr = models.FloatField(null=True, blank=True)
    annual_twrr = models.FloatField(null=True, blank=True)
    gain = models.FloatField(verbose_name=_('Gain'), null=True)
    daily_gain = models.FloatField(verbose_name=_('Daily Gain'), null=True)
    monthly_gain = models.FloatField(verbose_name=_('Monthly Gain'), null=True)
    annual_gain = models.FloatField(verbose_name=_('Annual Gain'), null=True)
    value_of_receivables = models.BigIntegerField(_('Value of Receivables'))

    class Meta:
        verbose_name_plural = 'Portfolio Manager Statistics'
        ordering = ['date']
        constraints = (
            models.UniqueConstraint(
                fields=['portfolio_manager', 'date'],
                name='portfolio_manager_per_date_unique_constraint',
            ),
        )

    @property
    def value_of_securities(self) -> int:
        return int((self.value_of_derivatives or 0) + (self.value_of_stocks or 0))

    @property
    def value_of_securities_minus_commission(self) -> int:
        return int(
            (self.value_of_derivatives or 0)
            + (self.value_of_stocks_minus_commission or 0)
        )

    @staticmethod
    def get_dummy_object(portfolio_manager, date):
        return PortfolioManagerStatistics(
            portfolio_manager=portfolio_manager,
            date=date,
            total_nav=0,
            total_nav_minus_commission=0,
            aum=0,
            aum_minus_commission=0,
            value_of_stocks=0,
            value_of_derivatives=0,
            twrr=0,
            monthly_twrr=0,
            annual_twrr=0,
            daily_twrr=0,
            gain=0,
            daily_gain=0,
            monthly_gain=0,
            annual_gain=0,
            value_of_receivables=0,
            value_of_stocks_minus_commission=0,
        )
