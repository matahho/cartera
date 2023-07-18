import uuid
from compositefk.fields import CompositeForeignKey

from django.db import models
from model_utils.models import TimeStampedModel

from portfolio.models import Portfolio
from securities.models import Security


class PortfolioItem(TimeStampedModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    security_id = models.IntegerField()
    security = CompositeForeignKey(
        Security,
        on_delete=models.PROTECT,
        related_name='portfolio_items',
        to_fields={'id': 'security_id'}
    )
    volume = models.IntegerField(default=0)

    portfolio = models.ForeignKey(
        Portfolio,
        on_delete=models.CASCADE,
        related_name='portfolio_items',
    )
    is_sold = models.BooleanField(default=False)
    untradeable_volume = models.IntegerField(default=0)
    # dividend = volume in date of assembly dividend meeting held * registered dividend per share
    dividend = models.IntegerField(default=0)
    is_dividend_paid = models.BooleanField(default=False)

    def __str__(self):
        return f'{self.portfolio} - {self.security}'
