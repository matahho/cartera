from django.db import models
from django.utils.translation import gettext_lazy as _

from securities.models import Security


class PortfolioManagerStatistics(models.Model):
    portfolio_manager = models.ForeignKey(
        to='accounts.User',
        on_delete=models.CASCADE,
    )
    total_nav = models.FloatField(_('Total NAV'))
    aum = models.FloatField(_('Asset Under Management'))
    balance = models.FloatField(_('Balance'))
    value_of_securities = models.FloatField(_('Value of Securities'))
    date = models.DateField()
    twrr = models.FloatField(null=True, blank=True)
    daily_twrr = models.FloatField(null=True, blank=True)
    monthly_twrr = models.FloatField(null=True, blank=True)
    annual_twrr = models.FloatField(null=True, blank=True)
    gain = models.FloatField(verbose_name=_('Gain'), null=True)
    daily_gain = models.FloatField(verbose_name=_('Daily Gain'), null=True)
    monthly_gain = models.FloatField(verbose_name=_('Monthly Gain'), null=True)
    annual_gain = models.FloatField(verbose_name=_('Annual Gain'), null=True)
    value_of_receivables = models.FloatField(_('Value of Receivables'))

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
    def total_nav_minus_commission(self):
        return self.total_nav - self.securities_sale_commission

    @property
    def aum_minus_commission(self):
        return self.aum - self.securities_sale_commission

    @property
    def securities_sale_commission(self):
        return self.value_of_securities * Security.STOCK_SALE_DEFAULT_COMMISSION_RATE
