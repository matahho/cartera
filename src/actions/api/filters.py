import datetime

import pytz
from django.conf import settings
from django.db.models import Q
from django.utils import timezone
from django_filters import rest_framework as filters

from actions.buys.models import Buy
from actions.capital_raise.models import CapitalRaise
from actions.checkouts.models import CheckoutAndWithdrawal, CheckoutAndDeposit
from actions.dps.models import DPS
from actions.models import BaseAction, ActionTypeChoice
from actions.sales.models import Sale
from actions.stock_right_dismissals.models import StockRightDismissal
from actions.stock_right_usages.models import StockRightUsage


class AllActionsFilter(filters.FilterSet):
    max_date = filters.DateFilter(method='filter_by_max_date')
    min_date = filters.DateFilter(method='filter_by_min_date')
    security_id = filters.CharFilter(method='filter_by_security')
    action_type = filters.MultipleChoiceFilter(
        field_name='action_type', distinct=False, choices=ActionTypeChoice.choices
    )

    class Meta:
        model = BaseAction
        fields = ('max_date', 'min_date')

    def _get_default_filter(self):
        return {'portfolio': self.request.portfolio}

    def filter_by_max_date(self, qs, field_name, max_date_str):
        max_date_obj = datetime.datetime.strptime(
            max_date_str, settings.DATE_STR_FORMAT
        )
        max_datetime = timezone.make_aware(
            max_date_obj, timezone=pytz.timezone('Asia/Tehran')
        )
        return qs.filter(datetime__lte=max_datetime)

    def filter_by_min_date(self, qs, field_name, min_date_str):
        min_date_obj = datetime.datetime.strptime(
            min_date_str, settings.DATE_STR_FORMAT
        )
        min_datetime = timezone.make_aware(
            min_date_obj, timezone=pytz.timezone('Asia/Tehran')
        )
        return qs.filter(datetime__gte=min_datetime)

    def filter_by_security(self, qs, field_name, security_enigma_id):
        default_filters = self._get_default_filter()
        buy_ids = list(
            Buy.objects.filter(
                security__enigma_id=security_enigma_id, **default_filters
            ).values_list('id', flat=True)
        )
        sale_ids = list(
            Sale.objects.filter(
                security__enigma_id=security_enigma_id, **default_filters
            ).values_list('id', flat=True)
        )
        capital_raise_ids = list(
            CapitalRaise.objects.filter(
                Q(security__enigma_id=security_enigma_id)
                | Q(stock_right_security__enigma_id=security_enigma_id),
                **default_filters
            ).values_list('id', flat=True)
        )
        dps_ids = list(
            DPS.objects.filter(
                security__enigma_id=security_enigma_id, **default_filters
            ).values_list('id', flat=True)
        )
        checkout_and_withdrawals_ids = list(
            CheckoutAndWithdrawal.objects.filter(
                security__enigma_id=security_enigma_id, **default_filters
            ).values_list('id', flat=True)
        )
        checkout_and_deposit_ids = list(
            CheckoutAndDeposit.objects.filter(
                security__enigma_id=security_enigma_id, **default_filters
            ).values_list('id', flat=True)
        )
        stock_right_usages_ids = list(
            StockRightUsage.objects.filter(
                Q(original_security__enigma_id=security_enigma_id)
                | Q(stock_right_security__enigma_id=security_enigma_id),
                **default_filters
            ).values_list('id', flat=True)
        )
        stock_right_dismissal_ids = list(
            StockRightDismissal.objects.filter(
                stock_right_security__enigma_id=security_enigma_id, **default_filters
            ).values_list('id', flat=True)
        )
        action_ids = (
            buy_ids
            + sale_ids
            + capital_raise_ids
            + dps_ids
            + checkout_and_deposit_ids
            + checkout_and_withdrawals_ids
            + stock_right_dismissal_ids
            + stock_right_usages_ids
        )

        return qs.filter(id__in=action_ids)
