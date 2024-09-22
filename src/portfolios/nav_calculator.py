from dataclasses import dataclass
from functools import cache

from django.db.models import F, BigIntegerField, Sum, Q
from django.db.models.functions import Cast

from actions.checkouts.models import CheckoutAndWithdrawal
from actions.deposits.models import Deposit
from actions.security_deposits.models import SecurityDeposit
from actions.security_withdrawals.models import SecurityWithdrawal
from actions.withdrawals.models import Withdrawal
from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from securities.analyzer import SecurityAnalyzer
from securities.models import Security, SecurityChange
from securities.models.security import OPTION_TYPES
from securities.price import get_price_of_security_for_a_date


@dataclass
class _OwnedSecurity:
    security: Security
    volume: int


class NAVCalculator:
    OPTION_QUERY_FILTER = Q(security__security_type__in=OPTION_TYPES)

    def __init__(
        self,
        filter_of_changes,
        receivable_qs,
        derivative_change_qs,
        unit_change_qs,
        balance_change_qs,
        derivatives_actions,
        target_date=None,
        stock_sale_commission_rate=Security.STOCK_SALE_DEFAULT_COMMISSION_RATE,
        cash_flow_qs=None,
    ):
        self.filter_of_changes = filter_of_changes
        self.target_date = target_date
        self.units = None
        self.balance = None
        self.value_of_receivables = None
        self.value_of_stocks = None
        self.value_of_derivatives = None
        self.total_nav = None
        self.total_nav_minus_commission = None
        self.aum = None
        self.aum_minus_commission = None
        self.stock_sale_commission_rate = stock_sale_commission_rate

        self._cash_flow_actions = cash_flow_qs and list(cash_flow_qs)
        self._receivables = list(receivable_qs)
        self._balance_changes = list(balance_change_qs)
        self._unit_changes = list(unit_change_qs)
        self._derivatives_security_changes = list(derivative_change_qs)
        self._derivative_actions = derivatives_actions

    def _get_units_for_a_date(self, date):
        total = 0
        for item in self._unit_changes:
            if item.datetime.date() > date:
                continue
            else:
                total += item.volume_change
        return total

    @cache
    def _get_balance_for_a_date(self, date):
        total = 0
        for item in self._balance_changes:
            if item.datetime.date() > date:
                continue
            else:
                total += item.change_amount
        return total

    @cache
    def _get_receivables_total_value_for_a_date(self, date):
        target_receivables = list(
            filter(lambda x: x.datetime.date() <= date, self._receivables)
        )
        return sum(
            receivable.get_discounted_value(date) for receivable in target_receivables
        )

    @cache
    def _get_value_of_stocks_for_a_date(self, date):
        owned_stocks = (
            SecurityChange.objects.filter(
                datetime__date__lte=date, **self.filter_of_changes
            )
            .exclude(self.OPTION_QUERY_FILTER)
            .values('security__enigma_id')
            .order_by('security__enigma_id')
            .annotate(total_volume=Sum('volume_change'))
            .exclude(total_volume=0)
        )
        return sum(
            (
                get_price_of_security_for_a_date(
                    owned_stock['security__enigma_id'], date
                )
                or Security.SECURITY_NOMINAL_PRICE
            )
            * owned_stock['total_volume']
            for owned_stock in owned_stocks
        )

    @cache
    def _get_value_of_derivatives_for_a_date(self, date):
        total_value = 0
        owned_derivatives = self._get_owned_securities_for_a_date(
            date, self._derivatives_security_changes
        )
        for owned_derivative in owned_derivatives:
            analyzer = SecurityAnalyzer(
                security=owned_derivative.security,
                target_datetime=get_timezone_adjusted_max_datetime_of_a_date(date),
                filter_kwargs=self.filter_of_changes,
                security_changes=self._derivatives_security_changes,
                base_actions_qs=self._derivative_actions,
            )
            analyzer.calculate_all()
            total_value += analyzer.cost
        return total_value

    @cache
    def _get_value_of_securities_for_a_date(self, date):
        return (self._get_value_of_stocks_for_a_date(date) or 0) + (
            self._get_value_of_derivatives_for_a_date(date) or 0
        )

    @cache
    def get_total_nav_for_a_date(self, date):
        balance = self._get_balance_for_a_date(date)
        receivables_total_value = self._get_receivables_total_value_for_a_date(date)
        value_of_securities = self._get_value_of_securities_for_a_date(date)
        return value_of_securities + receivables_total_value + balance

    @cache
    def get_total_nav_minus_commission_for_a_date(self, date):
        balance = self._get_balance_for_a_date(date)
        receivables_total_value = self._get_receivables_total_value_for_a_date(date)
        value_of_stocks_minus_commission = self._get_value_of_stocks_for_a_date(
            date
        ) * (1 - self.stock_sale_commission_rate)
        value_of_derivatives = self._get_value_of_derivatives_for_a_date(date)
        return (
            value_of_stocks_minus_commission
            + value_of_derivatives
            + receivables_total_value
            + balance
        )

    @cache
    def _get_aum_for_a_date(self, date):
        balance = self._get_balance_for_a_date(date)
        total_nav = self.get_total_nav_for_a_date(date)
        aum = total_nav
        if balance < 0:
            aum = total_nav - balance

        return aum

    @cache
    def _get_aum_minus_commission_for_a_date(self, date):
        balance = self._get_balance_for_a_date(date)
        total_nav_minus_commission = self.get_total_nav_minus_commission_for_a_date(
            date
        )
        aum = total_nav_minus_commission
        if balance < 0:
            aum = total_nav_minus_commission - balance

        return aum

    def get_total_net_cash_flow(self, start_date):
        if self._cash_flow_actions is None:
            return self._get_total_net_cash_flow_from_db(start_date)
        return self._get_total_net_cash_flow_from_cached_qs(start_date)

    def _get_total_net_cash_flow_from_cached_qs(self, start_date):
        target_actions = filter(
            lambda x: start_date < x.datetime.date() <= self.target_date,
            self._cash_flow_actions,
        )
        to_return = 0
        for item in target_actions:
            to_return += item.get_subclass_related_instance().get_net_cash_flow()
        return to_return

    def _get_total_net_cash_flow_from_db(self, start_date):
        withdrawals = Withdrawal.objects.filter(
            datetime__date__gt=start_date,
            datetime__date__lte=self.target_date,
            **self.filter_of_changes
        ).annotate(total=F('redemption_nav_per_unit') * F('redeemed_units'))
        checkout_and_withdrawals = CheckoutAndWithdrawal.objects.filter(
            datetime__date__gt=start_date,
            datetime__date__lte=self.target_date,
            **self.filter_of_changes
        ).annotate(total=F('receivable__amount'))
        deposits = Deposit.objects.filter(
            datetime__date__gt=start_date,
            datetime__date__lte=self.target_date,
            **self.filter_of_changes
        ).annotate(total=F('issuance_nav_per_unit') * F('issued_units'))
        security_withdrawals = SecurityWithdrawal.objects.filter(
            datetime__date__gt=start_date,
            datetime__date__lte=self.target_date,
            **self.filter_of_changes
        ).annotate(
            total=Cast('withdrawal_volume', output_field=BigIntegerField())
            * Cast('withdrawal_price', output_field=BigIntegerField())
        )
        security_deposits = SecurityDeposit.objects.filter(
            datetime__date__gt=start_date,
            datetime__date__lte=self.target_date,
            **self.filter_of_changes
        ).annotate(
            total=Cast('deposit_volume', output_field=BigIntegerField())
            * Cast('deposit_price', output_field=BigIntegerField())
        )
        return sum(
            deposit.total for deposit in list(deposits) + list(security_deposits)
        ) - sum(
            withdrawal.total
            for withdrawal in list(withdrawals)
            + list(security_withdrawals)
            + list(checkout_and_withdrawals)
        )

    def calculate_all(self):
        assert (
            self.target_date is not None
        ), 'target_date should be set in order to use calculate_all method'
        self.units = self._get_units_for_a_date(self.target_date)
        self.balance = self._get_balance_for_a_date(self.target_date)
        self.value_of_receivables = self._get_receivables_total_value_for_a_date(
            self.target_date
        )
        self.value_of_stocks = (
            self._get_value_of_stocks_for_a_date(self.target_date) or 0
        )
        self.value_of_derivatives = (
            self._get_value_of_derivatives_for_a_date(self.target_date) or 0
        )
        self.total_nav = self.get_total_nav_for_a_date(self.target_date)
        self.total_nav_minus_commission = (
            self.get_total_nav_minus_commission_for_a_date(self.target_date)
        )
        self.aum = self._get_aum_for_a_date(self.target_date)
        self.aum_minus_commission = self._get_aum_minus_commission_for_a_date(
            self.target_date
        )

    def _get_owned_securities_for_a_date(self, date, security_change_qs):
        owned_securities_dict = {}
        for item in security_change_qs:
            if item.datetime.date() > date:
                continue
            if item.security.id in owned_securities_dict:
                owned_securities_dict[item.security.id].volume += item.volume_change
            else:
                owned_securities_dict[item.security.id] = _OwnedSecurity(
                    security=item.security, volume=item.volume_change
                )
        return list(owned_securities_dict.values())
