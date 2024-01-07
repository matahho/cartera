from actions.deposits.models import Deposit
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
        start_of_interval_total_nav = self.get_start_of_interval_total_nav()
        end_of_interval_total_nav = self.get_end_of_interval_total_nav()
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
        withdraws = Withdrawal.objects.filter(
            datetime__date=self.end_date, portfolio=self.portfolio
        )
        deposits = Deposit.objects.filter(
            datetime__date=self.end_date, portfolio=self.portfolio
        )
        return sum([c_flow.get_total_value() for c_flow in [*withdraws, *deposits]])

    def get_end_of_interval_total_nav(self):
        if self.end_of_interval_statistics:
            return self.end_of_interval_statistics.total_nav
        return self.nav_calculator.get_total_nav_for_a_date(self.end_date)

    def get_start_of_interval_total_nav(self):
        if self.start_of_interval_statistics:
            return self.start_of_interval_statistics.total_nav
        return self.nav_calculator.get_total_nav_for_a_date(self.start_date)
