from django.db.models import Sum

from actions.deposits.models import Deposit
from actions.withdrawals.models import Withdrawal
from balance.models import BalanceChange
from receivables.models import ReceivableChange
from securities.models import SecurityChange, Security


class PortfolioManagerCashFlowInterval:
    def __init__(self, portfolio_manager, start_date, end_date):
        self.portfolio_manager = portfolio_manager
        self.start_date = start_date
        self.end_date = end_date
        self.net_cash_flow = self._get_end_of_interval_net_cash_flow()

    def get_twrr_return_rate(self):
        start_of_interval_total_nav = self._get_total_nav_for_a_date(self.start_date)
        end_of_interval_total_nav = self._get_total_nav_for_a_date(self.end_date)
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

    def _get_total_nav_for_a_date(self, date):
        balance = self._get_balance_for_a_date(date)
        receivables_total_value = self._get_receivables_total_value_for_a_date(date)
        value_of_securities = self._get_value_of_securities_for_a_date(date)
        return balance + value_of_securities + receivables_total_value

    def _get_balance_for_a_date(self, date):
        return (
            BalanceChange.objects.filter(
                portfolio__portfolio_manager=self.portfolio_manager,
                datetime__date__lte=date,
            ).aggregate(Sum('change_amount'))['change_amount__sum']
            or 0
        )

    def _get_receivables_total_value_for_a_date(self, date):
        return (
            ReceivableChange.objects.filter(
                portfolio__portfolio_manager=self.portfolio_manager,
                datetime__date__lte=date,
            ).aggregate(Sum('total_value_change'))['total_value_change__sum']
            or 0
        )

    def _get_value_of_securities_for_a_date(self, date):
        security_changes = (
            SecurityChange.objects.filter(
                portfolio__portfolio_manager=self.portfolio_manager,
                datetime__date__lte=date,
            )
            .values('security_id')
            .annotate(total_volume=Sum('volume_change'))
            .order_by('security_id')
        )
        return sum(
            self._get_security_price_for_a_date(security_change['security_id'])
            * security_change['total_volume']
            for security_change in security_changes
        )

    def _get_security_price_for_a_date(self, security_id):
        # TODO implement this correctly later
        return Security.objects.get(id=security_id).get_live_price()
