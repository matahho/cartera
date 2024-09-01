from django.db import models
from model_utils.models import TimeStampedModel, UUIDModel


class PortfolioNotification(TimeStampedModel, UUIDModel):
    portfolio = models.ForeignKey(
        'portfolios.Portfolio',
        on_delete=models.CASCADE,
        related_name='notifications',
    )
    message = models.TextField()
    read_at = models.DateTimeField(default=None, null=True, blank=True)

    class Meta:
        ordering = ('-created',)
