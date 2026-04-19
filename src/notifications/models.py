from django.db import models
from model_utils.models import TimeStampedModel, UUIDModel

from accounts.models import User


class UserNotification(TimeStampedModel, UUIDModel):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='notifications',
        null=True,
        blank=True,
    )
    portfolio = models.ForeignKey(
        'portfolios.Portfolio',
        on_delete=models.CASCADE,
        related_name='user_notifications',
    )

    content = models.TextField()
    read_at = models.DateTimeField(default=None, null=True, blank=True)

    class Meta:
        ordering = ('-created',)
