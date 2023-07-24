from django.db import models

from transactions.models import Transaction


class Cash(Transaction):
    DEPOSIT = 'D'
    WITHDRAW = 'W'
    transactions_choice = (
        (DEPOSIT, 'Deposit'),
        (WITHDRAW, 'Withdraw')
    )
    transaction_type = models.CharField(max_length=1, choices=transactions_choice)

    amount = models.FloatField(default=0)
    nav = models.FloatField()
    unit = models.FloatField()

    def __str__(self):
        return f'{self.get_transaction_type_display}_{self.amount}'
