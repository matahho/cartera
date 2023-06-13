import uuid

from django.db import models
from compositefk.fields import CompositeForeignKey
from model_utils.models import TimeStampedModel

from securities.models import Security


class RaiseInCapitalDecision(TimeStampedModel):
    """
    Raise in capital decisions that is published in codal will be saved in this model.
    some are made by board of directors, others made in exceptional meeting.
    """
    id = models.UUIDField(default=uuid.uuid4, primary_key=True, editable=False)
    security_id = models.IntegerField()
    security = CompositeForeignKey(
        Security,
        on_delete=models.CASCADE,
        related_name='raise_in_capital_decisions',
        to_fields={'id': 'security_id'}
    )
    tracing_number = models.IntegerField()
    is_revised = models.BooleanField()
    published_datetime = models.DateTimeField()
    decision_date = models.DateField()
    last_capital = models.BigIntegerField()

    # following fields are sources of raise in capital
    cash_incoming = models.BigIntegerField(help_text='مطالبات و اوردۀ نقدی')
    retained_earning = models.BigIntegerField(help_text='سود انباشته')
    reserved = models.BigIntegerField(help_text='اندوخته')
    revaluation = models.BigIntegerField(help_text='تجدید ارزیابی')
    stock_surplus = models.BigIntegerField(help_text='صرف سهام')

    @property
    def raise_in_capital_amount(self):
        """Total amount of raise in capital"""
        return sum([self.cash_incoming, self.stock_surplus, self.reserved, self.revaluation, self.stock_surplus])
