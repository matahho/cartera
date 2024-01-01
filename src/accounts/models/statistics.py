from django.db import models


class PortfolioManagerStatistics(models.Model):
    portfolio_manger = models.ForeignKey(
        to='accounts.User',
        on_delete=models.CASCADE,
    )
    date = models.DateField()
    twrr = models.FloatField()
    daily_twrr = models.FloatField(null=True, blank=True)
    monthly_twrr = models.FloatField(null=True, blank=True)
    annual_twrr = models.FloatField(null=True, blank=True)

    class Meta:
        verbose_name_plural = 'Portfolio Manager Statistics'
        ordering = ['date']
        constraints = (
            models.UniqueConstraint(
                fields=['portfolio_manager', 'date'],
                name='portfolio_manager_per_date_unique_constraint',
            ),
        )
