import datetime
import zoneinfo

from django.db.models import Q
from django.utils import timezone
from django_filters import rest_framework as filters

from actions.buys.models import Buy
from actions.capital_raise.models import CapitalRaise, CapitalRaiseRegistration
from actions.checkouts.models import CheckoutAndWithdrawal, CheckoutAndDeposit
from actions.dps.models import DPS
from actions.investment_yields.models import InvestmentYield
from actions.models import BaseAction, ActionTypeChoice
from actions.option_settlements.models import OptionSettlement
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit
from actions.security_withdrawals.models import SecurityWithdrawal
from actions.stock_right_dismissals.models import StockRightDismissal
from actions.stock_right_usages.models import StockRightUsage
from actions.underwrites.models import UnderwriteConversion
from actions.receivable_transfers.models import ReceivableTransfer
from securities.models.security import SecurityTypeChoices


class AllActionsFilter(filters.FilterSet):
    action_names_with_security_reference = {
        Buy,
        Sale,
        CapitalRaise,
        DPS,
        CheckoutAndWithdrawal,
        CheckoutAndDeposit,
        StockRightUsage,
        StockRightDismissal,
        SecurityWithdrawal,
        SecurityDeposit,
        CapitalRaiseRegistration,
        InvestmentYield,
        OptionSettlement,
        UnderwriteConversion,
        ReceivableTransfer,
    }
    max_date = filters.DateFilter(method='filter_by_max_date')
    min_date = filters.DateFilter(method='filter_by_min_date')
    security_id = filters.CharFilter(method='filter_by_security')
    action_type = filters.MultipleChoiceFilter(
        field_name='action_type', distinct=False, choices=ActionTypeChoice.choices
    )
    security_type = filters.MultipleChoiceFilter(
        method='filter_by_security_type', choices=SecurityTypeChoices.choices
    )
    descending = filters.BooleanFilter(method='descending_order')

    class Meta:
        model = BaseAction
        fields = ('max_date', 'min_date')

    def _get_default_filter(self):
        return {'portfolio': self.request.portfolio}

    def filter_by_max_date(self, qs, field_name, max_date):
        max_date = datetime.datetime.combine(max_date, datetime.time(0, 0, 0))
        max_date = max_date + datetime.timedelta(days=1)
        max_datetime = timezone.make_aware(
            max_date, timezone=zoneinfo.ZoneInfo('Asia/Tehran')
        )
        return qs.filter(datetime__lt=max_datetime)

    def filter_by_min_date(self, qs, field_name, min_date):
        min_date = datetime.datetime.combine(min_date, datetime.time(0, 0, 0))
        min_datetime = timezone.make_aware(
            min_date, timezone=zoneinfo.ZoneInfo('Asia/Tehran')
        )
        return qs.filter(datetime__gte=min_datetime)

    def filter_by_security(self, qs, field_name, security_enigma_id):
        postfix = 'enigma_id'
        default_filters = self._get_default_filter()
        target_actions = dict()
        for action in BaseAction.__subclasses__():
            lookups = action.get_security_reference_lookups_on_base_action()
            if lookups:
                target_actions[action] = lookups

        action_ids = []
        for action, lookups in target_actions.items():
            query = Q()
            for lookup in lookups:
                query |= Q(**{f'{lookup}__{postfix}': security_enigma_id})
            action_ids += (
                action.objects.filter(**default_filters)
                .filter(query)
                .values_list('id', flat=True)
            )

        return qs.filter(id__in=action_ids)

    def filter_by_security_type(self, qs, field_name, security_types):
        postfix = 'security_type__in'
        default_filters = self._get_default_filter()
        target_actions = dict()
        for action in BaseAction.__subclasses__():
            lookups = action.get_security_reference_lookups_on_base_action()
            if lookups:
                target_actions[action] = lookups

        action_ids = []
        for action, lookups in target_actions.items():
            query = Q()
            for lookup in lookups:
                query |= Q(**{f'{lookup}__{postfix}': security_types})
            action_ids += (
                action.objects.filter(**default_filters)
                .filter(query)
                .values_list('id', flat=True)
            )

        return qs.filter(id__in=action_ids)

    def descending_order(self, qs, field_name, descending):
        if not descending:
            return qs.order_by('datetime', 'created')
        return qs.order_by('-datetime', '-created')
