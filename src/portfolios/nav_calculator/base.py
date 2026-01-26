import logging
from dataclasses import dataclass
from functools import cache

from django.db.models import F, BigIntegerField, Q, Prefetch
from django.db.models.functions import Cast
from django.utils import timezone

from actions.checkouts.models import CheckoutAndWithdrawal
from actions.deposits.models import Deposit
from actions.models import ActionTypeChoice
from actions.security_deposits.models import SecurityDeposit
from actions.security_withdrawals.models import SecurityWithdrawal
from actions.withdrawals.models import Withdrawal
from commissions.commission_calculator import (
    CommissionCalculatorWithCache,
    DEFAULT_COMMISSIONS,
)
from securities.exceptions import CommissionDoesNotExists
from securities.models import (
    Security,
    SecurityWithTradeMarket,
    SecurityMarketChangeLog,
    SecurityAggregation,
)
from securities.models.security import OPTION_TYPES
from securities.price_v2 import Price

logger = logging.getLogger('django')


@dataclass
class _OwnedSecurity:
    security: Security
    volume: int


class BaseNAVCalculator:
    OPTION_QUERY_FILTER = Q(security__security_type__in=OPTION_TYPES)

    def __init__(
        self,
        receivables,
        derivative_changes,
        unit_changes,
        balance_changes,
        stock_security_changes,
        derivatives_actions,
        cash_flow_actions,
        target_datetime=timezone.now(),
        security_sales_dict=None,
        all_owned_securities_dict=None,
    ):
        self.filter_of_changes = self._create_filter_of_changes()
        self.target_datetime = target_datetime
        self.units = None
        self.balance = None
        self.value_of_receivables = None
        self.value_of_stocks = None
        self.value_of_derivatives = None
        self.value_of_stocks_minus_commission = None
        self.total_nav = None
        self.total_nav_minus_commission = None
        self.aum = None
        self.aum_minus_commission = None
        self.commission_calculator = CommissionCalculatorWithCache()

        self._cash_flow_actions = cash_flow_actions and list(cash_flow_actions)
        self._receivables = list(receivables)
        self._balance_changes = balance_changes
        self._unit_changes = list(unit_changes)
        self._stock_security_changes = stock_security_changes
        self._all_owned_securities_map = (
            all_owned_securities_dict or self._initialize_owned_securities_dict()
        )
        self._derivatives_security_changes = list(derivative_changes)
        self._derivative_actions = derivatives_actions
        self.security_sales_dict = security_sales_dict

    def _initialize_owned_securities_dict(self):
        owned_securities_dict = SecurityAggregation.get_traded_stocks_for_a_datetime(
            datetime=self.target_datetime,
            filter_kwargs=self.filter_of_changes,
            include_sold=True,
        )
        owned_securities = SecurityWithTradeMarket.objects.filter(
            enigma_id__in=owned_securities_dict.keys()
        ).prefetch_related('underwrite_detail', 'fund_detail')
        return {sec.enigma_id: sec for sec in owned_securities}

    def _get_units_for_a_datetime(self, datetime):
        return sum(
            u_change.volume_change
            for u_change in filter(
                lambda unit_change: unit_change.datetime <= datetime, self._unit_changes
            )
        )

    @cache
    def _get_balance_for_a_datetime(self, datetime):
        return sum(
            b_change.change_amount
            for b_change in filter(
                lambda balance_change: balance_change.datetime <= datetime,
                self._balance_changes,
            )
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
        owned_stocks_dict = self._get_owned_securities_for_a_datetime(
            datetime, self._stock_security_changes
        )
        price = Price()
        return sum(
            (
                price.get_price_of_security_for_a_date(enigma_id, datetime.date())
                or Security.SECURITY_NOMINAL_PRICE
            )
            * owned_security.volume
            for enigma_id, owned_security in owned_stocks_dict.items()
        )

    @cache
    def _get_value_of_stocks_minus_commission_for_a_datetime(self, datetime):
        owned_stocks_dict = self._get_owned_securities_for_a_datetime(
            datetime, self._stock_security_changes
        )
        owned_stocks_enigma_ids = list(owned_stocks_dict.keys())
        security_with_trade_market_map = {
            enigma_id: security_with_trade_market
            for enigma_id, security_with_trade_market in self._all_owned_securities_map.items()
            if enigma_id in owned_stocks_enigma_ids
        }
        price = Price()
        total = 0
        for enigma_id, owned_security in owned_stocks_dict.items():
            value = (
                price.get_price_of_security_for_a_date(enigma_id, datetime.date())
                or Security.SECURITY_NOMINAL_PRICE
            ) * owned_security.volume
            try:
                commission_rate = (
                    self.commission_calculator.get_commission_absolute_rate(
                        security_with_trade_market=security_with_trade_market_map[
                            enigma_id
                        ],
                        action_type=ActionTypeChoice.SALE,
                        date=datetime.date(),
                    )
                )
            except CommissionDoesNotExists:
                # logger.error(e, exc_info=True, extra={'combination': e.combination})

                commission_rate = DEFAULT_COMMISSIONS.get(
                    security_with_trade_market_map[enigma_id].security_type,
                    DEFAULT_COMMISSIONS['default'],
                )[ActionTypeChoice.SALE]
            total += value * (1 - commission_rate)
        return total

    @cache
    def _get_value_of_derivatives_for_a_datetime(self, datetime):
        raise NotImplementedError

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
        value_of_stocks_minus_commission = (
            self._get_value_of_stocks_minus_commission_for_a_datetime(datetime)
        )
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
        security_deposits = (
            SecurityDeposit.objects.filter(
                datetime__gt=start_datetime,
                datetime__lte=self.target_datetime,
                **self.filter_of_changes
            )
            .annotate(
                total=Cast('deposit_volume', output_field=BigIntegerField())
                * Cast('deposit_price', output_field=BigIntegerField())
            )
            .select_related('security')
            .prefetch_related(
                'security__fund_detail',
                'security__underwrite_detail',
                Prefetch(
                    'security__market_change_logs',
                    queryset=SecurityMarketChangeLog.objects.order_by(
                        'security_id', '-date'
                    ),
                    to_attr='security__trade_markets',
                ),
            )
        )
        for sec_depo in security_deposits:
            sec_depo.security.__class__ = SecurityWithTradeMarket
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
        self.value_of_stocks_minus_commission = (
            self._get_value_of_stocks_minus_commission_for_a_datetime(
                self.target_datetime
            )
            or 0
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
            if item.security.enigma_id in owned_securities_dict:
                owned_securities_dict[
                    item.security.enigma_id
                ].volume += item.volume_change
            else:
                owned_securities_dict[item.security.enigma_id] = _OwnedSecurity(
                    security=item.security, volume=item.volume_change
                )
        return owned_securities_dict

    def _create_filter_of_changes(self):
        raise NotImplementedError
