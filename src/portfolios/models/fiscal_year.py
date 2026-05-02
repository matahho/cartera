import uuid
from datetime import timedelta

from django.db import models, transaction
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel

from portfolios.exceptions import (
    PortfolioFiscalYearOverlapError,
    PortfolioFiscalYearInvalidDateError,
)


class PortfolioFiscalYear(TimeStampedModel):
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    start_date = models.DateField(verbose_name=_('Start Date'))
    end_date = models.DateField(verbose_name=_('End Date'))
    portfolio = models.ForeignKey(
        'portfolios.Portfolio', on_delete=models.CASCADE, verbose_name=_('Portfolio')
    )

    def check_overlap(self):
        qs = PortfolioFiscalYear.objects.filter(
            portfolio=self.portfolio,
        ).exclude(pk=self.pk)

        for fiscal_year in qs:
            if max(
                timedelta(0),
                min(fiscal_year.end_date, self.end_date)
                - max(fiscal_year.start_date, self.start_date),
            ):
                raise PortfolioFiscalYearOverlapError

    def save(self, *args, **kwargs):
        from portfolios.models import Portfolio

        if self.start_date >= self.end_date:
            raise PortfolioFiscalYearInvalidDateError(
                _('End date cannot be before start date')
            )
        with transaction.atomic():
            Portfolio.objects.select_for_update().get(pk=self.portfolio.pk)
            self.check_overlap()
            super().save(*args, **kwargs)
