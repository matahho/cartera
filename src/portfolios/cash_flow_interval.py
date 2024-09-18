from django.db.models import F, BigIntegerField
from django.db.models.functions import Cast

from actions.checkouts.models import CheckoutAndWithdrawal
from actions.deposits.models import Deposit
from actions.security_deposits.models import SecurityDeposit
from actions.security_withdrawals.models import SecurityWithdrawal
from actions.withdrawals.models import Withdrawal
from portfolios.nav_calculator import NAVCalculator
from securities.models import Security


class CashFlowInterval:
    def __init__(
        self,
        filter_kwargs,
        start_date,
        end_date,
        stock_sale_commission_rate=Security.STOCK_SALE_DEFAULT_COMMISSION_RATE,
        base_actions_qs=None,
    ):
        self.filter_kwargs = filter_kwargs
        self.start_date = start_date
        self.end_date = end_date
        self.base_actions_qs = base_actions_qs
        self.net_cash_flow = (
            self._get_end_of_interval_net_cash_flow_from_db()
            if self.base_actions_qs is None
            else self._get_end_of_interval_net_cash_flow_from_qs_cache()
        )
        self.nav_calculator = NAVCalculator(
            self.filter_kwargs,
            stock_sale_commission_rate=stock_sale_commission_rate,
            cash_flow_qs=self.base_actions_qs,
        )

    def get_twrr_return_rate(self):
        start_of_interval_total_nav = (
            self.get_start_of_interval_total_nav_minus_commission()
        )
        end_of_interval_total_nav = (
            self.get_end_of_interval_total_nav_minus_commission()
        )
        return (
            (
                float(
                    (end_of_interval_total_nav - self.net_cash_flow)
                    / start_of_interval_total_nav
                )
                - 1
            )
            if start_of_interval_total_nav is not None
            and end_of_interval_total_nav is not None
            and start_of_interval_total_nav
            else None
        )

    def _get_end_of_interval_net_cash_flow_from_db(self):
        withdrawals = Withdrawal.objects.filter(
            datetime__date=self.end_date, **self.filter_kwargs
        ).annotate(total=F('redemption_nav_per_unit') * F('redeemed_units'))
        checkout_and_withdrawals = CheckoutAndWithdrawal.objects.filter(
            datetime__date=self.end_date, **self.filter_kwargs
        ).annotate(total=F('receivable__amount'))
        deposits = Deposit.objects.filter(
            datetime__date=self.end_date, **self.filter_kwargs
        ).annotate(total=F('issuance_nav_per_unit') * F('issued_units'))

        security_withdrawals = SecurityWithdrawal.objects.filter(
            datetime__date=self.end_date, **self.filter_kwargs
        ).annotate(
            total=Cast('withdrawal_volume', output_field=BigIntegerField())
            * Cast('withdrawal_price', output_field=BigIntegerField())
        )
        security_deposits = SecurityDeposit.objects.filter(
            datetime__date=self.end_date, **self.filter_kwargs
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

    def _get_end_of_interval_net_cash_flow_from_qs_cache(self):
        target_actions = filter(
            lambda x: x.datetime.date() == self.end_date, self.base_actions_qs
        )
        to_return = 0
        for item in target_actions:
            to_return += item.get_subclass_related_instance().get_net_cash_flow()
        return to_return

    def get_end_of_interval_total_nav_minus_commission(self):
        return self.nav_calculator.get_total_nav_minus_commission_for_a_date(
            self.end_date
        )

    def get_start_of_interval_total_nav_minus_commission(self):
        return self.nav_calculator.get_total_nav_minus_commission_for_a_date(
            self.start_date
        )
