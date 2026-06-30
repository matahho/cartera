import uuid

from django.db import models
from model_utils.models import TimeStampedModel


class SecurityFilter(TimeStampedModel):
    portfolio = models.ForeignKey(
        'portfolios.Portfolio',
        on_delete=models.CASCADE,
        related_name='security_filters',
    )
    uuid = models.UUIDField(
        default=uuid.uuid4, editable=False, db_index=True, unique=True
    )
    name = models.CharField(max_length=256)
    securities = models.ManyToManyField(
        'securities.Security',
        related_name='security_filters',
    )

    class Meta:
        ordering = ['id']
        constraints = [
            models.UniqueConstraint(
                fields=['portfolio', 'name'],
                name='unique_portfolio_and_name_security_filter',
            ),
        ]

    def __str__(self):
        return f'{self.portfolio} - {self.name}'
