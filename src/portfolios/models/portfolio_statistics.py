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
    return_rate = models.FloatField(
        verbose_name=_('Return Rate (percentage)'),
    )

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
