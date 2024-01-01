import datetime
from functools import cache

from django.db.models import Sum, F
from django.utils import timezone

from actions.deposits.models import Deposit
from actions.withdrawals.models import Withdrawal
from balance.models import BalanceChange
from portfolios.models.portfolio_statistics import PortfolioStatistics
from receivables.models import ReceivableChange
from securities.models import SecurityAggregation, SecurityChange, Security
from units.models import UnitsChange


class CashFlowInterval:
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
        withdraws = Withdrawal.objects.filter(datetime__date=self.end_date)
        deposits = Deposit.objects.filter(datetime__date=self.end_date)
        return sum([c_flow.get_total_value() for c_flow in [*withdraws, *deposits]])

    def get_end_of_interval_total_nav(self):
        if self.end_of_interval_statistics:
            return self.end_of_interval_statistics.total_nav
        return self._get_total_nav_for_a_date(self.end_date)

    def get_start_of_interval_total_nav(self):
        if self.start_of_interval_statistics:
            return self.start_of_interval_statistics.total_nav
        return self._get_total_nav_for_a_date(self.start_date)

    def _get_total_nav_for_a_date(self, date):
        balance = self._get_balance_for_a_date(date)
        receivables_total_value = self._get_receivables_total_value_for_a_date(date)
        value_of_securities = self._get_value_of_securities_for_a_date(date)
        return balance + value_of_securities + receivables_total_value

    def _get_balance_for_a_date(self, date):
        return (
            BalanceChange.objects.filter(
                portfolio=self.portfolio, datetime__date__lte=date
            ).aggregate(Sum('change_amount'))['change_amount__sum']
            or 0
        )

    def _get_receivables_total_value_for_a_date(self, date):
        return (
            ReceivableChange.objects.filter(
                portfolio=self.portfolio, datetime__date__lte=date
            ).aggregate(Sum('total_value_change'))['total_value_change__sum']
            or 0
        )

    def _get_value_of_securities_for_a_date(self, date):
        security_changes = (
            SecurityChange.objects.filter(
                portfolio=self.portfolio, datetime__date__lte=date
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


class PortfolioAnalyzer:
    def __init__(self, portfolio):
        self.portfolio = portfolio
        self.start_date = self._get_portfolio_start_date()
        self.end_date = timezone.now().date()
        self.units = self._get_units()
        self.balance = self._get_balance()
        self.receivables_total_value = self._get_receivables_total_value()
        self.value_of_securities = self._get_value_of_securities()
        self.total_nav = (
            self.value_of_securities + self.receivables_total_value + self.balance
        )
        self.aum = self.total_nav
        if self.balance < 0:
            self.aum = self.total_nav - self.balance
        self.nav_per_unit = self.total_nav / self.units if self.units else 0
        self.portfolio_start_nav_per_unit = self._get_start_nav_per_unit()
        self.twrr = self._calculate_twrr()
        self.mwrr = self._calculate_mwrr()
        self.daily_twrr = self._calculate_daily_twrr()
        self.monthly_twrr = self._calculate_monthly_twrr()
        self.annual_twrr = self._calculate_annual_twrr()
        self.monthly_mwrr = self._calculate_monthly_mwrr()
        self.annual_mwrr = self._calculate_annual_mwrr()

    def _calculate_daily_twrr(self):
        yesterday = timezone.now().date() - datetime.timedelta(days=1)
        if self.start_date > yesterday:
            return None
        return self._calculate_twrr(yesterday)

    def _calculate_monthly_twrr(self):
        one_month_ago = timezone.now().date() - datetime.timedelta(days=30)
        if self.start_date > one_month_ago:
            return None
        return self._calculate_twrr(one_month_ago)

    def _calculate_annual_twrr(self):
        one_year_ago = timezone.now().date() - datetime.timedelta(days=365)
        if self.start_date > one_year_ago:
            return None
        return self._calculate_twrr(one_year_ago)

    def _calculate_monthly_mwrr(self):
        one_month_ago = timezone.now().date() - datetime.timedelta(days=30)
        if self.start_date > one_month_ago:
            return None
        return self._calculate_mwrr(one_month_ago)

    def _calculate_annual_mwrr(self):
        one_year_ago = timezone.now().date() - datetime.timedelta(days=365)
        if self.start_date > one_year_ago:
            return None
        return self._calculate_mwrr(one_year_ago)

    def _get_units(self):
        return (
            UnitsChange.objects.filter(
                portfolio=self.portfolio,
            ).aggregate(
                Sum('volume_change')
            )['volume_change__sum']
            or 0
        )

    def _get_portfolio_start_date(self):
        first_action = self.portfolio.actions.first()
        if first_action:
            return first_action.datetime.date()
        return self.portfolio.created.date()

    def _get_balance(self):
        return (
            BalanceChange.objects.filter(
                portfolio=self.portfolio,
            ).aggregate(
                Sum('change_amount')
            )['change_amount__sum']
            or 0
        )

    def _get_receivables_total_value(self):
        return (
            ReceivableChange.objects.filter(
                portfolio=self.portfolio,
            ).aggregate(
                Sum('total_value_change')
            )['total_value_change__sum']
            or 0
        )

    def _get_value_of_securities(self):
        portfolio_security_aggregations = SecurityAggregation.objects.filter(
            portfolio=self.portfolio
        )
        security_values = [
            security_aggregation.total_volume
            * security_aggregation.security.get_live_price()
            for security_aggregation in portfolio_security_aggregations
        ]
        return sum(security_values)

    def _get_start_nav_per_unit(self):
        first_statistics = PortfolioStatistics.objects.filter(
            portfolio=self.portfolio
        ).first()
        return first_statistics.nav_per_unit if first_statistics else 1000

    def _calculate_twrr(self, start_date=None):
        """
        for every cash flow(withdrawal or deposit) we have an interval, then TWRR formula is as follows:
            TWRR = (r1+1)*(r2+1)*.....*(rn+1) - 1
            ri = return rate of interval i
            ri formula is as follows:
               ri = (total_nav_at_end_of_interval - total_cash_flow_at_end_of_interval) / total_nav_at_start_of_interval
        """
        if not start_date:
            start_date = self.start_date
        cash_flow_intervals = self._get_cash_flow_intervals(start_date)
        if not cash_flow_intervals:
            return None
        twrr = 1
        for interval in cash_flow_intervals:
            interval_return_rate = interval.get_twrr_return_rate()
            if interval_return_rate is None:
                return None
            twrr *= 1 + interval_return_rate
        twrr -= 1
        return twrr

    @cache
    def _get_cash_flow_intervals(self, start_date):
        withdrawals = Withdrawal.objects.filter(
            portfolio=self.portfolio,
            datetime__date__gte=start_date,
            datetime__date__lte=self.end_date,
        )
        deposits = Deposit.objects.filter(
            portfolio=self.portfolio,
            datetime__date__gte=start_date,
            datetime__date__lte=self.end_date,
        )
        cash_flows = list(withdrawals) + list(deposits)
        cash_flow_dates = set([cash_flow.datetime.date() for cash_flow in cash_flows])
        cash_flow_dates = sorted([*cash_flow_dates])
        cash_flow_intervals = []

        if cash_flow_dates:
            for i in range(len(cash_flow_dates) - 1):
                cash_flow_intervals.append(
                    CashFlowInterval(
                        self.portfolio, cash_flow_dates[i], cash_flow_dates[i + 1]
                    )
                )
            if self.end_date > cash_flow_dates[-1]:
                cash_flow_intervals.append(
                    CashFlowInterval(self.portfolio, cash_flow_dates[-1], self.end_date)
                )
            if start_date < cash_flow_dates[0]:
                cash_flow_intervals = [
                    CashFlowInterval(self.portfolio, start_date, cash_flow_dates[0])
                ] + cash_flow_intervals
        else:
            cash_flow_intervals = [
                CashFlowInterval(self.portfolio, start_date, self.end_date)
            ]

        return cash_flow_intervals

    def _calculate_mwrr(self, start_date=None):
        """
        for every cash flow(withdrawal or deposit) we have an interval, formula for MWRR is as follows:
            mwrr = (total_nav_at_end_of_last_interval - total_nav_at_start_of_first_interval - total_of_all_cash_flows)
             / (total_nav_at_start_of_first_interval + sum(interval_net_cash_flow * interval_distance_from_last_date))

            distance from last day is in days
            to calculate net cashflows, withdrawals are considered with negative sign and deposits are considered with
             positive sign
        :return:
        """
        if not start_date:
            start_date = self.start_date
        total_net_cash_flow = self._get_total_net_cash_flow(start_date)
        cash_flow_intervals = self._get_cash_flow_intervals(start_date)
        if not cash_flow_intervals:
            return None
        total_net_money_weighted_cash_flow = 0
        total_days = (self.end_date - start_date).days
        if total_days <= 0:
            return None
        for cash_flow_interval in cash_flow_intervals:
            net_money_weighted_cash_flow = (
                cash_flow_interval.net_cash_flow
                * (self.end_date - cash_flow_interval.end_date).days
                / total_days
            )
            total_net_money_weighted_cash_flow += net_money_weighted_cash_flow

        mwrr = (
            cash_flow_intervals[-1].get_end_of_interval_total_nav()
            - cash_flow_intervals[0].get_start_of_interval_total_nav()
            - total_net_cash_flow
        ) / (
            cash_flow_intervals[0].get_start_of_interval_total_nav()
            + total_net_money_weighted_cash_flow
        )
        return mwrr

    def _get_total_net_cash_flow(self, start_date):
        withdrawals = Withdrawal.objects.filter(
            portfolio=self.portfolio,
            datetime__date__gte=start_date,
            datetime__date__lte=self.end_date,
        ).annotate(total=F('redemption_nav_per_unit') * F('redeemed_units'))
        deposits = Deposit.objects.filter(
            portfolio=self.portfolio,
            datetime__date__gte=start_date,
            datetime__date__lte=self.end_date,
        ).annotate(total=F('issuance_nav_per_unit') * F('issued_units'))
        return sum(deposit.total for deposit in list(deposits)) - sum(
            withdrawal.total for withdrawal in list(withdrawals)
        )
