import uuid

from django.apps import apps as django_apps
from django.contrib.postgres.indexes import BTreeIndex
from django.db import models, transaction
from django.db.models import Q
from django.db.models.signals import post_delete
from django.dispatch import receiver
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel

from accounts.statistics_management import (
    add_date_to_portfolio_manager_statistics_recalculation,
)
from core.utils.string_utils import camel_case_to_snake_case
from portfolios.statistics_management import (
    add_date_to_portfolio_statistics_recalculation,
)
from securities.models import Security


class BaseActionQuerySet(models.QuerySet):
    def prefetch_subclasses(self):
        related_subclasses = [
            rel.get_accessor_name()
            for rel in self.model._meta.related_objects
            if rel.one_to_one and issubclass(rel.related_model, self.model)
        ]
        return self.prefetch_related(*related_subclasses)

    def prefetch_subclasses_and_their_security_relations(self):
        lookups = []

        for rel in self.model._meta.related_objects:
            if rel.one_to_one and issubclass(rel.related_model, self.model):
                accessor = rel.get_accessor_name()
                lookups.append(accessor)

                subclass_model = rel.related_model
                for field in subclass_model._meta.fields:
                    if field.is_relation and field.many_to_one:
                        if field.related_model.__name__ == 'Security':
                            lookups.append(f'{accessor}__{field.name}')

        return self.prefetch_related(*lookups).prefetch_related(
            'checkoutandwithdrawal',
            'checkoutanddeposit',
            'checkoutandwithdrawal__receivable__causal_action',
            'checkoutanddeposit__receivable__causal_action',
            'checkoutandwithdrawal__receivable__security',
            'checkoutanddeposit__receivable__security',
            'checkoutandwithdrawal__receivable__causal_action__dps',
            'checkoutanddeposit__receivable__causal_action__dps',
            'checkoutandwithdrawal__receivable__causal_action__receivabletransfer',
            'checkoutanddeposit__receivable__causal_action__receivabletransfer',
            'checkoutandwithdrawal__receivable__causal_action__stockrightdismissal',
            'checkoutanddeposit__receivable__causal_action__stockrightdismissal',
        )

    def create(self, *args, **kwargs):
        raise NotImplementedError('Use create_manual or create_with_explicit_actor')

    def create_with_explicit_actor(self, actor, *args, **kwargs):
        obj = self.model(**kwargs)
        self._for_write = True
        # TODO We change these lines only to call `set_actor`. This is prone to errors in case in next versions of
        #  Django, create method changes, those changes will not be reflected here.

        obj.set_actor(actor)
        obj.save(force_insert=True, using=self.db)
        return obj

    def create_manual(self, *args, **kwargs):
        return self.create_with_explicit_actor(
            actor=ActorChoice.MANUAL, *args, **kwargs
        )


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
    DENIED_STOCK_RIGHT_USAGE = 'denied_stock_right_usage', _('Denied Stock Right Usage')
    STOCK_RIGHT_USAGE = 'stock_right_usage', _('Stock Right Usage')
    STOCK_RIGHT_DISMISSAL = 'stock_right_dismissal', _('Stock Right Dismissal')
    SECURITY_DEPOSIT = 'security_deposit', _('Security Deposit')
    SECURITY_WITHDRAWAL = 'security_withdrawal', _('Security Withdrawal')
    CAPITAL_RAISE_REGISTRATION = 'capital_raise_registration', _(
        'Capital Raise Registration'
    )
    INVESTMENT_YIELD = 'investment_yield', _('Investment Yield')
    OPTION_SETTLEMENT = 'option_settlement', _('Option Settlement')
    UNDERWRITE_CONVERSION = 'underwrite_conversion', _('Underwrite Conversion')
    INCOME = 'income', _('Income')
    RECEIVABLE_TRANSFER = 'receivable_transfer', _('Receivable Transfer')
    COST_AMENDMENT = 'cost_amendment', _('Cost Amendment')


class TradeTypeChoices(models.TextChoices):
    BUY = ActionTypeChoice.BUY, ActionTypeChoice.BUY.label
    SALE = ActionTypeChoice.SALE, ActionTypeChoice.SALE.label


ACTION_SUBCLASS_MAP = {
    ActionTypeChoice.DEPOSIT: 'deposits.Deposit',
    ActionTypeChoice.WITHDRAWAL: 'withdrawals.Withdrawal',
    ActionTypeChoice.BUY: 'buys.Buy',
    ActionTypeChoice.SALE: 'sales.Sale',
    ActionTypeChoice.CAPITAL_RAISE: 'capital_raise.CapitalRaise',
    ActionTypeChoice.PORTFOLIO_MANAGER_COMMISSION: 'portfolio_manager_commissions.PortfolioManagerCommission',
    ActionTypeChoice.FINANCIAL_COST: 'financial_costs.FinancialCost',
    ActionTypeChoice.DPS: 'dps.DPS',
    ActionTypeChoice.CHECKOUT_AND_DEPOSIT: 'checkouts.CheckoutAndDeposit',
    ActionTypeChoice.CHECKOUT_AND_WITHDRAWAL: 'checkouts.CheckoutAndWithdrawal',
    ActionTypeChoice.DENIED_STOCK_RIGHT_USAGE: 'denied_stock_right_usages.DeniedStockRightUsage',
    ActionTypeChoice.STOCK_RIGHT_USAGE: 'stock_right_usages.StockRightUsage',
    ActionTypeChoice.STOCK_RIGHT_DISMISSAL: 'stock_right_dismissals.StockRightDismissal',
    ActionTypeChoice.SECURITY_DEPOSIT: 'security_deposits.SecurityDeposit',
    ActionTypeChoice.SECURITY_WITHDRAWAL: 'security_withdrawals.SecurityWithdrawal',
    ActionTypeChoice.CAPITAL_RAISE_REGISTRATION: 'capital_raise.CapitalRaiseRegistration',
    ActionTypeChoice.INVESTMENT_YIELD: 'investment_yields.InvestmentYield',
    ActionTypeChoice.OPTION_SETTLEMENT: 'option_settlements.OptionSettlement',
    ActionTypeChoice.UNDERWRITE_CONVERSION: 'underwrites.UnderwriteConversion',
    ActionTypeChoice.INCOME: 'income.Income',
    ActionTypeChoice.RECEIVABLE_TRANSFER: 'receivable_transfers.ReceivableTransfer',
    ActionTypeChoice.COST_AMENDMENT: 'cost_amendments.CostAmendment',
}


class ActorChoice(models.TextChoices):
    MANUAL = 'manual'
    ENIGMA_EVENT_PUBLISHER = 'enigma_event_publisher'
    DDN_IMPORTER = 'ddn_importer'
    ANOTHER_ACTION_SIDE_EFFECT = 'action_side_effect'
    ADMIN_IMPORTER = 'admin_importer'
    ADMIN_ACTIVITY = 'admin_activity'
    DARA_IMPORTER = 'dara_importer'
    SAHRA_IMPORTER = 'sahra_importer'


class BaseAction(TimeStampedModel):
    uuid = models.UUIDField(
        default=uuid.uuid4, editable=False, db_index=True, unique=True
    )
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
    actor = models.CharField(
        _('Actor'),
        default=ActorChoice.MANUAL,
        max_length=30,
        choices=ActorChoice.choices,
    )
    tracing_number = models.CharField(
        _('Tracing Number'), max_length=50, null=True, blank=True, default=None
    )

    objects: models.Manager = BaseActionQuerySet.as_manager()

    def set_actor(self, actor):
        self._actor = actor
        self.actor = actor

    def _is_actor_set_explicitly(self):
        if not hasattr(self, '_actor') or self._actor is None:
            return False
        return True

    def save(self, *args, **kwargs):
        """
        Update is mapped to delete and create to simplify logic.
        we set type when method is not update to set it only once.
        full_clean called after we set type to prevent from validation error because of not set type.
        """
        is_actor_set = self._is_actor_set_explicitly()
        if not is_actor_set:
            raise Exception(
                'Set actor explicitly (call set_actor) before saving the action.'
            )

        with transaction.atomic():
            if self.pk:
                self.delete()
            else:
                self._set_type()

            self.full_clean(
                exclude=['portfolio', 'security', 'baseaction_ptr'],
                validate_unique=False,
                validate_constraints=False,
            )
            super().save(*args, **kwargs)
            self._apply_changes()

        add_date_to_portfolio_manager_statistics_recalculation(
            self.portfolio.portfolio_manager.enigma_id, self.datetime.date()
        )

        add_date_to_portfolio_statistics_recalculation(
            self.portfolio.uuid, self.datetime.date()
        )

        if self.actor == ActorChoice.ENIGMA_EVENT_PUBLISHER:
            self.notify_user_of_event_publisher_created_action()

    def _apply_changes(self):
        raise NotImplementedError

    def _create_journal_entries(self):
        raise NotImplementedError

    def _set_type(self):
        raise NotImplementedError

    def accept(self, obj):
        instance = self
        if self.__class__ is BaseAction:
            instance = self.get_subclass_related_instance()
        method_name = self._get_visitor_method_name()
        try:
            method = getattr(obj, method_name)
        except AttributeError:
            raise Exception(f'{obj.__class__} must implement {method_name}')

        return method(instance)

    def get_subclass_instance(self):
        SubclassModel = django_apps.get_model(ACTION_SUBCLASS_MAP[self.action_type])
        return SubclassModel.objects.get(uuid=self.uuid)

    def get_subclass_related_instance(self):
        if self.__class__ in BaseAction.__subclasses__():
            return self
        related_name = django_apps.get_model(
            ACTION_SUBCLASS_MAP[self.action_type]
        ).__name__.lower()
        return getattr(self, related_name)

    def _get_visitor_method_name(self):
        subclass_module = ACTION_SUBCLASS_MAP[self.action_type]
        subclass_name = subclass_module.split('.')[-1]
        snake_case_name = (
            camel_case_to_snake_case(subclass_name) if subclass_name != 'DPS' else 'dps'
        )
        return f'visit_{snake_case_name}'

    def notify_user_of_event_publisher_created_action(self):
        pass

    @classmethod
    def get_security_reference_lookups_on_base_action(cls):
        if cls is BaseAction:
            raise Exception('This method should only be called on inherited classes')
        fields = cls._get_model_with_security_reference()._meta.fields
        return [
            f'{cls._get_security_lookup_str(item.name)}'
            for item in filter(
                lambda field: isinstance(field, models.ForeignKey)
                and field.related_model is Security,
                fields,
            )
        ]

    @classmethod
    def _get_model_with_security_reference(cls):
        return cls

    @classmethod
    def _get_security_lookup_str(cls, security_field):
        return security_field

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(actor=ActorChoice.MANUAL)
                | (~Q(actor=ActorChoice.MANUAL) & Q(tracing_number__isnull=False)),
                name='check_tracing_number_provided',
            ),
        ]
        ordering = ['datetime']
        indexes = (
            BTreeIndex(fields=['portfolio', 'datetime']),
            BTreeIndex(fields=['modified']),
            BTreeIndex(fields=['portfolio', 'action_type']),
            BTreeIndex(fields=['action_type']),
            models.Index(fields=['portfolio', 'action_type', 'datetime']),
            models.Index(fields=['tracing_number']),
        )


@receiver(post_delete, sender=BaseAction)
def update_portfolio_statistics_after_action_deletion(sender, instance, **kwargs):
    """
    We have written this signal in order to recalculate statistics after action is deleted in queryset.
    We could override the delete method but in deletion on queryset the recalculation does not get called.
    """
    deleted_action_date = instance.datetime.date()
    portfolio = instance.portfolio
    add_date_to_portfolio_statistics_recalculation(
        portfolio_uuid=portfolio.uuid, date=deleted_action_date
    )
    portfolio.last_action_deletion_datetime = timezone.now()
    portfolio.save(update_fields=['last_action_deletion_datetime'])


@receiver(post_delete, sender=BaseAction)
def update_portfolio_manager_statistics_after_action_deletion(
    sender, instance, **kwargs
):
    deleted_action_date = instance.datetime.date()
    portfolio = instance.portfolio
    add_date_to_portfolio_manager_statistics_recalculation(
        user_enigma_id=portfolio.portfolio_manager.enigma_id, date=deleted_action_date
    )
