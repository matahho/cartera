from actions.deposits.models import Deposit
from actions.withdrawals.models import Withdrawal
from portfolios.nav_calculator import NAVCalculator


class PortfolioManagerCashFlowInterval:
    def __init__(self, portfolio_manager, start_date, end_date):
        self.portfolio_manager = portfolio_manager
        self.start_date = start_date
        self.end_date = end_date
        self.net_cash_flow = self._get_end_of_interval_net_cash_flow()
        self.nav_calculator = NAVCalculator(
            {'portfolio__portfolio_manager': self.portfolio_manager}
        )

    def get_twrr_return_rate(self):
        start_of_interval_total_nav = (
            self.nav_calculator.get_total_nav_minus_commission_for_a_date(
                self.start_date
            )
        )
        end_of_interval_total_nav = (
            self.nav_calculator.get_total_nav_minus_commission_for_a_date(self.end_date)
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
        withdraws = Withdrawal.objects.filter(
            datetime__date=self.end_date,
            portfolio__portfolio_manager=self.portfolio_manager,
        )
        deposits = Deposit.objects.filter(
            datetime__date=self.end_date,
            portfolio__portfolio_manager=self.portfolio_manager,
        )
        return sum([c_flow.get_total_value() for c_flow in [*withdraws, *deposits]])
