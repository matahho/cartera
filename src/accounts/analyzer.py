import datetime
from functools import cache

from django.utils import timezone

from actions.checkouts.models import CheckoutAndWithdrawal
from actions.deposits.models import Deposit
from actions.models import BaseAction
from actions.security_deposits.models import SecurityDeposit
from actions.security_withdrawals.models import SecurityWithdrawal
from actions.withdrawals.models import Withdrawal
from portfolios.cash_flow_interval import CashFlowInterval
from portfolios.nav_calculator import NAVCalculator


class PortfolioManagerPerformanceAnalyzer:
    def __init__(self, portfolio_manager, target_date=None):
        self.target_date = target_date
        if not self.target_date:
            self.target_date = timezone.now().date()
        self.portfolio_manager = portfolio_manager
        self.twrr = None
        self.daily_twrr = None
        self.monthly_twrr = None
        self.annual_twrr = None
        self.nav_calculator = NAVCalculator(
            {'portfolio__portfolio_manager': self.portfolio_manager}, self.target_date
        )
        self.gain = None
        self.daily_gain = None
        self.monthly_gain = None
        self.annual_gain = None
        self._calculate_all()

    def _calculate_all(self):
        first_action = BaseAction.objects.filter(
            portfolio__portfolio_manager=self.portfolio_manager
        ).first()
        if not first_action:
            return
        self.start_date = first_action.datetime.date()
        if self.target_date < self.start_date:
            return

        self.twrr = self._calculate_twrr()
        self.daily_twrr = self._calculate_daily_twrr()
        self.monthly_twrr = self._calculate_monthly_twrr()
        self.annual_twrr = self._calculate_annual_twrr()
        self.nav_calculator.calculate_all()
        self.gain = self._calculate_gain()
        self.daily_gain = self._calculate_daily_gain()
        self.monthly_gain = self._calculate_monthly_gain()
        self.annual_gain = self._calculate_annual_gain()

    def _calculate_gain(self, start_date=None):
        if not start_date:
            start_date = self.start_date

        end_total_nav = self.nav_calculator.get_total_nav_minus_commission_for_a_date(
            self.target_date
        )
        start_nav = self.nav_calculator.get_total_nav_minus_commission_for_a_date(
            start_date
        )
        net_cash_flow = self.nav_calculator.get_total_net_cash_flow(start_date)
        return end_total_nav - start_nav - net_cash_flow

    def _calculate_monthly_gain(self):
        one_month_ago = self.target_date - datetime.timedelta(days=30)
        if self.start_date > one_month_ago:
            return None
        return self._calculate_gain(one_month_ago)

    def _calculate_daily_gain(self):
        yesterday = self.target_date - datetime.timedelta(days=1)
        if self.start_date > yesterday:
            return None
        return self._calculate_gain(yesterday)

    def _calculate_annual_gain(self):
        one_year_ago = self.target_date - datetime.timedelta(days=365)
        if self.start_date > one_year_ago:
            return None
        return self._calculate_gain(one_year_ago)

    def _calculate_daily_twrr(self):
        yesterday = self.target_date - datetime.timedelta(days=1)
        if self.start_date > yesterday:
            return None
        return self._calculate_twrr(yesterday)

    def _calculate_monthly_twrr(self):
        one_month_ago = self.target_date - datetime.timedelta(days=30)
        if self.start_date > one_month_ago:
            return None
        return self._calculate_twrr(one_month_ago)

    def _calculate_annual_twrr(self):
        one_year_ago = self.target_date - datetime.timedelta(days=365)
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
        checkout_and_withdrawals = CheckoutAndWithdrawal.objects.filter(
            portfolio__portfolio_manager=self.portfolio_manager,
            datetime__date__gte=start_date,
            datetime__date__lte=self.target_date,
        )
        deposits = Deposit.objects.filter(
            portfolio__portfolio_manager=self.portfolio_manager,
            datetime__date__gte=start_date,
            datetime__date__lte=self.target_date,
        )
        security_withdrawals = SecurityWithdrawal.objects.filter(
            portfolio__portfolio_manager=self.portfolio_manager,
            datetime__date__gte=start_date,
            datetime__date__lte=self.target_date,
        )
        security_deposits = SecurityDeposit.objects.filter(
            portfolio__portfolio_manager=self.portfolio_manager,
            datetime__date__gte=start_date,
            datetime__date__lte=self.target_date,
        )
        cash_flows = (
            list(withdrawals)
            + list(deposits)
            + list(security_deposits)
            + list(security_withdrawals)
            + list(checkout_and_withdrawals)
        )
        cash_flow_dates = set([cash_flow.datetime.date() for cash_flow in cash_flows])
        cash_flow_dates = sorted([*cash_flow_dates])
        cash_flow_intervals = []

        if cash_flow_dates:
            for i in range(len(cash_flow_dates) - 1):
                cash_flow_intervals.append(
                    CashFlowInterval(
                        {'portfolio__portfolio_manager': self.portfolio_manager},
                        cash_flow_dates[i],
                        cash_flow_dates[i + 1],
                    )
                )
            if self.target_date > cash_flow_dates[-1]:
                cash_flow_intervals.append(
                    CashFlowInterval(
                        {'portfolio__portfolio_manager': self.portfolio_manager},
                        cash_flow_dates[-1],
                        self.target_date,
                    )
                )
            if start_date < cash_flow_dates[0]:
                cash_flow_intervals = [
                    CashFlowInterval(
                        {'portfolio__portfolio_manager': self.portfolio_manager},
                        start_date,
                        cash_flow_dates[0],
                    )
                ] + cash_flow_intervals
        else:
            cash_flow_intervals = [
                CashFlowInterval(
                    {'portfolio__portfolio_manager': self.portfolio_manager},
                    start_date,
                    self.target_date,
                )
            ]

        return cash_flow_intervals
