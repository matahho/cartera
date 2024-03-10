from django.db.models import F

from actions.deposits.models import Deposit
from actions.security_deposits.models import SecurityDeposit
from actions.security_withdrawals.models import SecurityWithdrawal
from actions.withdrawals.models import Withdrawal
from portfolios.models.portfolio_statistics import PortfolioStatistics
from portfolios.nav_calculator import NAVCalculator


class PortfolioCashFlowInterval:
    def __init__(self, portfolio, start_date, end_date):
        self.portfolio = portfolio
        self.start_date = start_date
        self.end_date = end_date
        self.start_of_interval_statistics = PortfolioStatistics.objects.filter(
            portfolio=self.portfolio, date=self.start_date
        ).first()
        self.end_of_interval_statistics = PortfolioStatistics.objects.filter(
            portfolio=self.portfolio, date=self.end_date
        ).first()
        self.net_cash_flow = self._get_end_of_interval_net_cash_flow()
        self.nav_calculator = NAVCalculator({'portfolio': self.portfolio})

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
            if start_of_interval_total_nav and end_of_interval_total_nav
            else None
        )

    def _get_end_of_interval_net_cash_flow(self):
        withdrawals = Withdrawal.objects.filter(
            datetime__date=self.end_date, portfolio=self.portfolio
        ).annotate(total=F('redemption_nav_per_unit') * F('redeemed_units'))
        deposits = Deposit.objects.filter(
            datetime__date=self.end_date, portfolio=self.portfolio
        ).annotate(total=F('issuance_nav_per_unit') * F('issued_units'))
        security_withdrawals = SecurityWithdrawal.objects.filter(
            datetime__date=self.end_date, portfolio=self.portfolio
        ).annotate(total=F('withdrawal_volume') * F('withdrawal_price'))
        security_deposits = SecurityDeposit.objects.filter(
            datetime__date=self.end_date, portfolio=self.portfolio
        ).annotate(total=F('deposit_volume') * F('deposit_price'))
        return sum(
            deposit.total for deposit in list(deposits) + list(security_deposits)
        ) - sum(
            withdrawal.total
            for withdrawal in list(withdrawals) + list(security_withdrawals)
        )

    def get_end_of_interval_total_nav_minus_commission(self):
        return self.nav_calculator.get_total_nav_minus_commission_for_a_date(
            self.end_date
        )

    def get_start_of_interval_total_nav_minus_commission(self):
        return self.nav_calculator.get_total_nav_minus_commission_for_a_date(
            self.start_date
        )
