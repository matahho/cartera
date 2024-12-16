from django.db import models
from model_utils.models import TimeStampedModel
import uuid


class UnderwriteDetails(TimeStampedModel):
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    security = models.OneToOneField(
        'securities.Security',
        on_delete=models.CASCADE,
        related_name='underwrite_detail',
    )
    underlying_asset = models.ForeignKey(
        'securities.Security',
        on_delete=models.CASCADE,
        related_name='underwrite_underwrite_details',
    )

    conversion_date = models.DateField()

    def __str__(self):
        return f'{self.security} underwrite of {self.underlying_asset}'

    class Meta:
        verbose_name_plural = 'Underwrite Details'
        constraints = [
            models.UniqueConstraint(
                fields=['security'],
                name='underwrite_details_unique_per_security',
            )
        ]
