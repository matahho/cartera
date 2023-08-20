import operator

from django.db import models, transaction
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator

from transactions.models import Transaction


class CashQuerySet(models.QuerySet):
    def deposit_exists_earlier(self, date):
        return self.filter(
            transaction_type=Cash.CashChoices.DEPOSIT, date__lte=date
        ).exists()


class Cash(Transaction):
    class CashChoices(models.TextChoices):
        DEPOSIT = 'D', _('Deposit')
        WITHDRAW = 'W', _('Withdraw')

        def operator(self):
            if self.name == 'DEPOSIT':
                return operator.pos
            elif self.name == 'WITHDRAW':
                return operator.neg

    transaction_type = models.CharField(max_length=1, choices=CashChoices.choices)

    nav = models.DecimalField(
        max_digits=15, decimal_places=3, validators=[MinValueValidator(0)]
    )
    units = models.DecimalField(max_digits=15, decimal_places=3)

    objects = CashQuerySet.as_manager()

    @property
    def operator(self):
        return self.CashChoices(self.transaction_type).operator()

    @property
    def amount(self):
        return self.units * self.nav

    @property
    def _old_amount(self):
        if getattr(self, '_old_values'):
            return self._old_values['units'] * self._old_values['nav']

    def __str__(self):
        return f'{self.get_transaction_type_display()}_{self.amount}'

    def _update_portfolio(self, amount, units):
        self.portfolio.change_balance(amount)
        self.portfolio.issuance_redemption_units(units)
        self.portfolio.save()

    def save(self, *args, **kwargs):
        self.units = self.operator(abs(self.units))
        with transaction.atomic():
            old_amount = 0
            old_units = 0

            if self.pk:
                old_amount = self._old_amount
                old_units = self._old_values['units']

            self._update_portfolio(self.amount - old_amount, self.units - old_units)

            super().save(*args, **kwargs)

    def delete(self, using=None, keep_parents=False):
        with transaction.atomic():
            self._update_portfolio(-self.amount, -self.units)

            super().delete(using, keep_parents)
