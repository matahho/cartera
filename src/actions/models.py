import uuid

from django.db import models, transaction
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel


class ActionTypeChoice(models.TextChoices):
    DEPOSIT = 'deposit', _('Deposit')
    WITHDRAWAL = 'withdrawal', _('Withdrawal')
    BUY = 'buy', _('Buy')
    SALE = 'sale', _('Sale')
    CAPITAL_RAISE = 'capital_raise', _('Capital Raise')
    PORTFOLIO_MANAGER_COMMISSION = 'pm_commission', _('Portfolio Manager Commission')
    FINANCIAL_COST = 'financial_cost', _('Financial Cost')
    DPS = 'dps', _('Dividend Per Share')
    CHECKOUT_AND_DEPOSIT = 'checkout_and_deposit', _('Checkout and Deposit')
    CHECKOUT_AND_WITHDRAWAL = 'checkout_and_withdrawal', _('Checkout and Withdrawal')
    STOCK_RIGHT_USAGE = 'stock_right_usage', _('Stock Right Usage')
    STOCK_RIGHT_DISMISSAL = 'stock_right_dismissal', _('Stock Right Dismissal')


class BaseSecurityPerformanceVisitor:
    def visit_security_performance(
        self, security_performance, volume, cost, sold_volume, sold_value
    ):
        raise NotImplementedError


class BaseAction(BaseSecurityPerformanceVisitor, TimeStampedModel):
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, db_index=True)
    action_type = models.CharField(
        max_length=30,
        choices=ActionTypeChoice.choices,
    )
    datetime = models.DateTimeField()
    portfolio = models.ForeignKey(
        to='portfolios.Portfolio',
        verbose_name=_('Portfolio'),
        on_delete=models.CASCADE,
        related_name='actions',
    )

    def save(self, *args, **kwargs):
        """
        Update is mapped to delete and create to simplify logic.
        we set type when method is not update to set it only once.
        full_clean called after we set type to prevent from validation error because of not set type.
        """
        with transaction.atomic():
            if self.pk:
                self.delete()
            else:
                self._set_type()

            self.full_clean()
            super().save(*args, **kwargs)
            self._apply_changes()

    def _apply_changes(self):
        raise NotImplementedError

    def _set_type(self):
        raise NotImplementedError
