from django.db import models
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel

from securities.models.industry_choices import INDUSTRY_CHOICE


class Security(TimeStampedModel):
    COMMISSION_RATE = 0.0088
    SECURITY_NOMINAL_PRICE = 1_000
    name = models.CharField(max_length=256)
    symbol = models.CharField(max_length=256)
    industry_code = models.CharField(
        choices=INDUSTRY_CHOICE, max_length=100, null=True, blank=True, default=None
    )
    enigma_id = models.CharField(max_length=256)
    live_last_price = models.FloatField(
        _('Live Last Trade Price'), null=True, blank=True, default=None
    )
    live_close_price = models.FloatField(
        _('Live Close Price'), null=True, blank=True, default=None
    )
    yesterday_price = models.FloatField(
        _('Yesterday Price'), null=True, blank=True, default=None
    )

    objects = models.Manager()

    def __str__(self):
        return f'{self.name} ({self.symbol})'

    class Meta:
        verbose_name = 'securities'
        verbose_name_plural = 'securities'
        ordering = ['id']
        constraints = (
            models.UniqueConstraint(
                fields=['enigma_id'], name='enigma_id_unique_constraint'
            ),
        )

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def get_live_price(self):
        # TODO add a strategy to choose between last trade or close price
        return self.live_close_price or 100
