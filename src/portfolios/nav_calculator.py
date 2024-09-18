from functools import cache

from django.db.models import Sum, F, Q, BigIntegerField
from django.db.models.functions import Cast

from actions.checkouts.models import CheckoutAndWithdrawal
from actions.deposits.models import Deposit
from actions.security_deposits.models import SecurityDeposit
from actions.security_withdrawals.models import SecurityWithdrawal
from actions.withdrawals.models import Withdrawal
from balance.models import BalanceChange
from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from receivables.models import Receivable
from securities.analyzer import SecurityAnalyzer
from securities.models import SecurityChange, Security
from securities.models.security import OPTION_TYPES
from securities.price import get_price_of_security_for_a_date
from units.models import UnitsChange


class NAVCalculator:
    OPTION_QUERY_FILTER = Q(security__security_type__in=OPTION_TYPES)

    def __init__(
        self,
        filter_of_changes,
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
        self.cash_flow_qs = cash_flow_qs
        self.receivables = Receivable.objects.filter(
            **self.filter_of_changes
        ).select_related('checkout_and_deposit', 'checkout_and_withdrawal')
        if self.target_date:
            self.receivables = self.receivables.filter(
                datetime__date__lte=self.target_date
            )
        self.receivables = list(self.receivables)

    def _get_units_for_a_date(self, date):
        return (
            UnitsChange.objects.filter(
                datetime__date__lte=date, **self.filter_of_changes
            ).aggregate(Sum('volume_change'))['volume_change__sum']
            or 0
        )

    @cache
    def _get_balance_for_a_date(self, date):
        changes = BalanceChange.objects.filter(
            datetime__date__lte=date, **self.filter_of_changes
        )
        return changes.aggregate(Sum('change_amount'))['change_amount__sum'] or 0

    @cache
    def _get_receivables_total_value_for_a_date(self, date):
        target_receivables = list(
            filter(lambda x: x.datetime.date() <= date, self.receivables)
        )
        return sum(
            receivable.get_discounted_value(date) for receivable in target_receivables
        )

    @cache
    def _get_value_of_stocks_for_a_date(self, date):
        security_changes = (
            SecurityChange.objects.filter(
                datetime__date__lte=date, **self.filter_of_changes
            )
            .exclude(self.OPTION_QUERY_FILTER)
            .values('security__enigma_id')
            .annotate(total_volume=Sum('volume_change'))
            .order_by('security__enigma_id')
        )
        return sum(
            (
                get_price_of_security_for_a_date(
                    security_change['security__enigma_id'], date
                )
                or Security.SECURITY_NOMINAL_PRICE
            )
            * security_change['total_volume']
            for security_change in security_changes
        )

    @cache
    def _get_value_of_derivatives_for_a_date(self, date):
        total_value = 0
        owned_options = (
            SecurityChange.objects.filter(
                self.OPTION_QUERY_FILTER,
                datetime__date__lte=date,
                **self.filter_of_changes
            )
            .values('security__enigma_id')
            .annotate(total_volume=Sum('volume_change'))
            .order_by('security__enigma_id')
        )
        for security_change in owned_options:
            analyzer = SecurityAnalyzer(
                security=Security.objects.get(
                    enigma_id=security_change['security__enigma_id']
                ),
                target_datetime=get_timezone_adjusted_max_datetime_of_a_date(date),
                filter_kwargs=self.filter_of_changes,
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
        if self.cash_flow_qs is None:
            return self._get_total_net_cash_flow_from_db(start_date)
        return self._get_total_net_cash_flow_from_cached_qs(start_date)

    def _get_total_net_cash_flow_from_cached_qs(self, start_date):
        target_actions = filter(
            lambda x: start_date < x.datetime.date() <= self.target_date,
            self.cash_flow_qs,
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
