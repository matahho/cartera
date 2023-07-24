from compositefk.fields import CompositeForeignKey
from django.db import models

from securities.models import Security
from transactions.models import Transaction


class Trade(Transaction):
    BUY = 'B'
    SELL = 'S'
    transactions_choice = (
        (BUY, 'Buy'),
        (SELL, 'Sell')
    )
    transaction_type = models.CharField(max_length=1, choices=transactions_choice)

    price = models.FloatField()
    volume = models.IntegerField()
    value = models.FloatField()

    security_id = models.IntegerField()
    security = CompositeForeignKey(
        Security,
        on_delete=models.CASCADE,
        related_name='Trade',
        to_fields={'id': 'security_id'}
    )

    def __str__(self):
        return f'{self.get_transaction_type_display()}_{self.security} (volume:{self.volume}, price:{self.price})'
