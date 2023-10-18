from django.db import models
from model_utils.models import TimeStampedModel

from securities.models.industry_choices import INDUSTRY_CHOICE


class Security(TimeStampedModel):
    name = models.CharField(max_length=256)
    symbol = models.CharField(max_length=256)
    enigma_uuid = models.UUIDField()
    industry_id = models.CharField(
        choices=INDUSTRY_CHOICE, max_length=100, null=True, blank=True, default=None
    )
    enigma_id = models.CharField(max_length=256)
    objects = models.Manager()

    def __str__(self):
        return f'{self.name} ({self.symbol})'

    class Meta:
        verbose_name = 'securities'
        verbose_name_plural = 'securities'
        ordering = ['id']
        constraints = (
            models.UniqueConstraint(
                fields=['enigma_uuid'], name='enigma_uuid_unique_constraint'
            ),
        )

    @property
    def live_price(self):
        # TODO implement this
        return 100

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)
