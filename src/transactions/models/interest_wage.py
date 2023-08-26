from django.db import (
    models,
    transaction
)
from django.utils.translation import gettext_lazy as _

from transactions.models import Transaction


class InterestWage(Transaction):
    class InterestWageChoices(models.TextChoices):
        MANAGER_WAGE = 'M', _('Manager Wage')
        SELL = 'I', _('Interest')

    transaction_type = models.CharField(max_length=1, choices=InterestWageChoices.choices)
    value = models.FloatField()

    def __str__(self):
        return f'{self.get_transaction_type_display()} (value:{self.value}'

    def _update_portfolio(self, value):
        self.portfolio.change_balance(amount=value)
        self.portfolio.save()

    def save(self, *args, **kwargs):
        with transaction.atomic():
            if self.pk:
                self._update_portfolio(self._old_values['value'])

            self._update_portfolio(-1 * self.value)

            super().save(args, kwargs)

    def delete(self, using=None, keep_parents=False):
        self._update_portfolio(self.value)

        super().delete(using, keep_parents)
