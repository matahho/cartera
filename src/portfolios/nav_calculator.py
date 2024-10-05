from dataclasses import dataclass
from functools import cache

from django.db.models import F, BigIntegerField, Sum, Q
from django.db.models.functions import Cast

from actions.capital_raise.models import CapitalRaise
from actions.checkouts.models import CheckoutAndWithdrawal
from actions.deposits.models import Deposit
from actions.models import ActionTypeChoice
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
        self.target_datetime = (
            target_date and get_timezone_adjusted_max_datetime_of_a_date(target_date)
        )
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
        self._balance_change_qs = balance_change_qs
        self._unit_changes = list(unit_change_qs)
        self._derivatives_security_changes = list(derivative_change_qs)
        self._derivative_actions = derivatives_actions

    def _get_units_for_a_datetime(self, datetime):
        total = 0
        for item in self._unit_changes:
            if item.datetime > datetime:
                continue
            else:
                total += item.volume_change
        return total

    @cache
    def _get_balance_for_a_datetime(self, datetime):
        return (
            self._balance_change_qs.filter(datetime__lte=datetime)
            .aggregate(total=Sum('change_amount'))
            .get('total')
            or 0
        )

    @cache
    def _get_receivables_total_value_for_a_datetime(self, datetime):
        target_receivables = list(
            filter(lambda x: x.datetime <= datetime, self._receivables)
        )
        return sum(
            receivable.get_discounted_value(datetime.date())
            for receivable in target_receivables
        )

    @cache
    def _get_value_of_stocks_for_a_datetime(self, datetime):
        owned_stocks = (
            SecurityChange.objects.filter(
                datetime__lte=datetime, **self.filter_of_changes
            )
            .exclude(self.OPTION_QUERY_FILTER)
            .exclude(action__action_type=ActionTypeChoice.CAPITAL_RAISE)
            .values('security__enigma_id')
            .order_by('security__enigma_id')
            .annotate(total_volume=Sum('volume_change'))
        )
        stocks_dict = {}
        for item in owned_stocks:
            stocks_dict[item['security__enigma_id']] = item['total_volume']
        capital_raises = CapitalRaise.objects.filter(
            datetime__lte=datetime, **self.filter_of_changes
        ).select_related('security')
        for item in capital_raises:
            stocks_dict[item.security.enigma_id] = (
                stocks_dict.get(item.security.enigma_id, 0)
                + item.get_dynamic_issued_bonus_share_volume()
            )
            if item.stock_right_security:
                stocks_dict[item.stock_right_security.enigma_id] = (
                    stocks_dict.get(item.stock_right_security.enigma_id, 0)
                    + item.get_dynamic_issued_stocks_right_volume()
                )

        owned_stocks = [
            {'security__enigma_id': k, 'total_volume': v}
            for k, v in stocks_dict.items()
            if v != 0
        ]

        return sum(
            (
                get_price_of_security_for_a_date(
                    owned_stock['security__enigma_id'], datetime.date()
                )
                or Security.SECURITY_NOMINAL_PRICE
            )
            * owned_stock['total_volume']
            for owned_stock in owned_stocks
        )

    @cache
    def _get_value_of_derivatives_for_a_datetime(self, datetime):
        total_value = 0
        owned_derivatives = self._get_owned_securities_for_a_datetime(
            datetime, self._derivatives_security_changes
        )
        for owned_derivative in owned_derivatives:
            analyzer = SecurityAnalyzer(
                security=owned_derivative.security,
                target_datetime=datetime,
                filter_kwargs=self.filter_of_changes,
                security_changes=self._derivatives_security_changes,
                base_actions_qs=self._derivative_actions,
            )
            analyzer.calculate_all()
            total_value += analyzer.cost
        return total_value

    @cache
    def _get_value_of_securities_for_a_datetime(self, datetime):
        return (self._get_value_of_stocks_for_a_datetime(datetime) or 0) + (
            self._get_value_of_derivatives_for_a_datetime(datetime) or 0
        )

    @cache
    def get_total_nav_for_a_datetime(self, datetime):
        balance = self._get_balance_for_a_datetime(datetime)
        receivables_total_value = self._get_receivables_total_value_for_a_datetime(
            datetime
        )
        value_of_securities = self._get_value_of_securities_for_a_datetime(datetime)
        return value_of_securities + receivables_total_value + balance

    @cache
    def get_total_nav_minus_commission_for_a_datetime(self, datetime):
        balance = self._get_balance_for_a_datetime(datetime)
        receivables_total_value = self._get_receivables_total_value_for_a_datetime(
            datetime
        )
        value_of_stocks_minus_commission = self._get_value_of_stocks_for_a_datetime(
            datetime
        ) * (1 - self.stock_sale_commission_rate)
        value_of_derivatives = self._get_value_of_derivatives_for_a_datetime(datetime)
        return (
            value_of_stocks_minus_commission
            + value_of_derivatives
            + receivables_total_value
            + balance
        )

    @cache
    def _get_aum_for_a_datetime(self, datetime):
        balance = self._get_balance_for_a_datetime(datetime)
        total_nav = self.get_total_nav_for_a_datetime(datetime)
        aum = total_nav
        if balance < 0:
            aum = total_nav - balance

        return aum

    @cache
    def _get_aum_minus_commission_for_a_datetime(self, datetime):
        balance = self._get_balance_for_a_datetime(datetime)
        total_nav_minus_commission = self.get_total_nav_minus_commission_for_a_datetime(
            datetime
        )
        aum = total_nav_minus_commission
        if balance < 0:
            aum = total_nav_minus_commission - balance

        return aum

    def get_total_net_cash_flow(self, start_datetime):
        if self._cash_flow_actions is None:
            return self._get_total_net_cash_flow_from_db(start_datetime)
        return self._get_total_net_cash_flow_from_cached_qs(start_datetime)

    def _get_total_net_cash_flow_from_cached_qs(self, start_datetime):
        target_actions = filter(
            lambda x: start_datetime < x.datetime <= self.target_datetime,
            self._cash_flow_actions,
        )
        to_return = 0
        for item in target_actions:
            to_return += item.get_subclass_related_instance().get_net_cash_flow()
        return to_return

    def _get_total_net_cash_flow_from_db(self, start_datetime):
        withdrawals = Withdrawal.objects.filter(
            datetime__gt=start_datetime,
            datetime__lte=self.target_datetime,
            **self.filter_of_changes
        ).annotate(total=F('redemption_nav_per_unit') * F('redeemed_units'))
        checkout_and_withdrawals = CheckoutAndWithdrawal.objects.filter(
            datetime__gt=start_datetime,
            datetime__lte=self.target_datetime,
            **self.filter_of_changes
        ).annotate(total=F('receivable__amount'))
        deposits = Deposit.objects.filter(
            datetime__gt=start_datetime,
            datetime__lte=self.target_datetime,
            **self.filter_of_changes
        ).annotate(total=F('issuance_nav_per_unit') * F('issued_units'))
        security_withdrawals = SecurityWithdrawal.objects.filter(
            datetime__gt=start_datetime,
            datetime__lte=self.target_datetime,
            **self.filter_of_changes
        ).annotate(
            total=Cast('withdrawal_volume', output_field=BigIntegerField())
            * Cast('withdrawal_price', output_field=BigIntegerField())
        )
        security_deposits = SecurityDeposit.objects.filter(
            datetime__gt=start_datetime,
            datetime__lte=self.target_datetime,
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
            self.target_datetime is not None
        ), 'target_date should be set in order to use calculate_all method'
        self.units = self._get_units_for_a_datetime(self.target_datetime)
        self.balance = self._get_balance_for_a_datetime(self.target_datetime)
        self.value_of_receivables = self._get_receivables_total_value_for_a_datetime(
            self.target_datetime
        )
        self.value_of_stocks = (
            self._get_value_of_stocks_for_a_datetime(self.target_datetime) or 0
        )
        self.value_of_derivatives = (
            self._get_value_of_derivatives_for_a_datetime(self.target_datetime) or 0
        )
        self.total_nav = self.get_total_nav_for_a_datetime(self.target_datetime)
        self.total_nav_minus_commission = (
            self.get_total_nav_minus_commission_for_a_datetime(self.target_datetime)
        )
        self.aum = self._get_aum_for_a_datetime(self.target_datetime)
        self.aum_minus_commission = self._get_aum_minus_commission_for_a_datetime(
            self.target_datetime
        )

    def _get_owned_securities_for_a_datetime(self, datetime, security_change_qs):
        owned_securities_dict = {}
        for item in security_change_qs:
            if item.datetime > datetime:
                continue
            if item.security.id in owned_securities_dict:
                owned_securities_dict[item.security.id].volume += item.volume_change
            else:
                owned_securities_dict[item.security.id] = _OwnedSecurity(
                    security=item.security, volume=item.volume_change
                )
        return list(owned_securities_dict.values())
