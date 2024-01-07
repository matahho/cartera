import datetime
from functools import cache

from django.utils import timezone

from accounts.cash_flow_interval import PortfolioManagerCashFlowInterval
from actions.deposits.models import Deposit
from actions.models import BaseAction
from actions.withdrawals.models import Withdrawal


class PortfolioManagerPerformanceAnalyzer:
    def __init__(self, portfolio_manager, target_date=None):
        self.target_date = target_date
        if not self.target_date:
            self.target_date = timezone.now().date()
        self.portfolio_manager = portfolio_manager
        first_action = BaseAction.objects.filter(
            portfolio__portfolio_manager=self.portfolio_manager
        ).first()
        if not first_action:
            return
        self.start_date = first_action.datetime.date()
        self.twrr = self._calculate_twrr()
        self.daily_twrr = self._calculate_daily_twrr()
        self.monthly_twrr = self._calculate_monthly_twrr()
        self.annual_twrr = self._calculate_annual_twrr()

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
            portfolio__portfolio_manager=self.portfolio_manager,
            datetime__date__gte=start_date,
            datetime__date__lte=self.target_date,
        )
        deposits = Deposit.objects.filter(
            portfolio__portfolio_manager=self.portfolio_manager,
            datetime__date__gte=start_date,
            datetime__date__lte=self.target_date,
        )
        cash_flows = list(withdrawals) + list(deposits)
        cash_flow_dates = set([cash_flow.datetime.date() for cash_flow in cash_flows])
        cash_flow_dates = sorted([*cash_flow_dates])
        cash_flow_intervals = []

        if cash_flow_dates:
            for i in range(len(cash_flow_dates) - 1):
                cash_flow_intervals.append(
                    PortfolioManagerCashFlowInterval(
                        self.portfolio_manager,
                        cash_flow_dates[i],
                        cash_flow_dates[i + 1],
                    )
                )
            if self.target_date > cash_flow_dates[-1]:
                cash_flow_intervals.append(
                    PortfolioManagerCashFlowInterval(
                        self.portfolio_manager, cash_flow_dates[-1], self.target_date
                    )
                )
            if start_date < cash_flow_dates[0]:
                cash_flow_intervals = [
                    PortfolioManagerCashFlowInterval(
                        self.portfolio_manager, start_date, cash_flow_dates[0]
                    )
                ] + cash_flow_intervals
        else:
            cash_flow_intervals = [
                PortfolioManagerCashFlowInterval(
                    self.portfolio_manager, start_date, self.target_date
                )
            ]

        return cash_flow_intervals
