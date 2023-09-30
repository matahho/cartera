from django.db import models
from model_utils.models import TimeStampedModel


class Security(TimeStampedModel):
    name = models.CharField(max_length=256)
    symbol = models.CharField(max_length=256)
    enigma_id = models.CharField(max_length=64)
    objects = models.Manager()

    def __str__(self):
        return f'{self.name} ({self.symbol})'

    class Meta:
        verbose_name = 'securities'
        verbose_name_plural = 'securities'
        ordering = ['id']

    @property
    def live_price(self):
        # TODO implement this
        return 100
