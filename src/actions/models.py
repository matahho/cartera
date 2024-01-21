import uuid

from django.apps import apps as django_apps
from django.db import models, transaction
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel

from core.utils.string_utils import camel_case_to_snake_case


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


ACTION_SUBCLASS_MAP = {
    ActionTypeChoice.DEPOSIT: 'deposits.Deposit',
    ActionTypeChoice.WITHDRAWAL: 'Withdrawals.Withdrawal',
    ActionTypeChoice.BUY: 'buys.Buy',
    ActionTypeChoice.SALE: 'sales.Sale',
    ActionTypeChoice.CAPITAL_RAISE: 'capital_raise.CapitalRaise',
    ActionTypeChoice.PORTFOLIO_MANAGER_COMMISSION: 'portfolio_manager_commissions.PortfolioManagerCommission',
    ActionTypeChoice.FINANCIAL_COST: 'financial_costs.FinancialCost',
    ActionTypeChoice.DPS: 'dps.DPS',
    ActionTypeChoice.CHECKOUT_AND_DEPOSIT: 'checkouts.CheckoutAndDeposit',
    ActionTypeChoice.CHECKOUT_AND_WITHDRAWAL: 'checkouts.CheckoutAndWithdrawal',
    ActionTypeChoice.STOCK_RIGHT_USAGE: 'stock_right_usages.StockRightUsage',
    ActionTypeChoice.STOCK_RIGHT_DISMISSAL: 'stock_right_dismissals.StockRightDismissal',
}


class BaseAction(TimeStampedModel):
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

    def accept(self, obj):
        action_subclass_instance = self._get_subclass_instance()
        method_name = self._get_visitor_method_name()
        try:
            method = getattr(obj, method_name)
        except AttributeError:
            raise Exception(f'{obj} must implement {method_name}')

        return method(action_subclass_instance)

    def _get_subclass_instance(self):
        SubclassModel = django_apps.get_model(ACTION_SUBCLASS_MAP[self.action_type])
        return SubclassModel.objects.get(uuid=self.uuid)

    def _get_visitor_method_name(self):
        subclass_module = ACTION_SUBCLASS_MAP[self.action_type]
        subclass_name = subclass_module.split('.')[-1]
        snake_case_name = (
            camel_case_to_snake_case(subclass_name) if subclass_name != 'DPS' else 'dps'
        )
        return f'visit_{snake_case_name}'
