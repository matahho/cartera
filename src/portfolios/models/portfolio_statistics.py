from django.db import models
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel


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
    units = models.PositiveIntegerField(
        verbose_name=_('Units'),
    )
    nav_per_unit = models.FloatField(
        verbose_name=_('NAV Per Unit'),
    )
    aum = models.FloatField(
        verbose_name=_('Asset Under Management'),
    )
    mwrr = models.FloatField(verbose_name=_('Money Weighted Return Rate'), null=True)
    twrr = models.FloatField(verbose_name=_('Time Weighted Return Rate'), null=True)
    monthly_mwrr = models.FloatField(verbose_name=_('Monthly MWRR'), null=True)
    monthly_twrr = models.FloatField(verbose_name=_('Monthly TWRR'), null=True)
    annual_mwrr = models.FloatField(verbose_name=_('Annual MWRR'), null=True)
    annual_twrr = models.FloatField(verbose_name=_('Annual TWRR'), null=True)

    @property
    def total_nav(self):
        return self.nav_per_unit * self.units

    class Meta:
        verbose_name_plural = 'Portfolio Statistics'
        ordering = ['date']
        constraints = (
            models.UniqueConstraint(
                fields=['portfolio', 'date'],
                name='portfolio_per_date_unique_constraint',
            ),
        )
