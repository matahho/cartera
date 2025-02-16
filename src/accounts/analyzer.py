import datetime
from functools import cache
from itertools import chain
from operator import attrgetter

from django.db.models import Q
from django.utils import timezone

from actions.buys.models import Buy
from actions.models import BaseAction, ActionTypeChoice
from actions.option_settlements.models import OptionSettlement
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit
from actions.security_withdrawals.models import SecurityWithdrawal
from balance.models import BalanceChange
from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from portfolios.cash_flow_interval import DateTimeAccurateCashFlowInterval
from portfolios.nav_calculator.concrete_calculators import PortfolioManagerNAVCalculator
from receivables.models import Receivable
from securities.models import SecurityChange
from securities.models.security import OPTION_TYPES
from units.models import UnitsChange


class PortfolioManagerPerformanceAnalyzer:
    OPTION_QUERY_FILTER = Q(security__security_type__in=OPTION_TYPES)

    def __init__(self, portfolio_manager, target_date=None):
        self.target_datetime = (
            target_date and get_timezone_adjusted_max_datetime_of_a_date(target_date)
        ) or timezone.now()
        if not self.target_datetime:
            self.target_datetime = timezone.now().date()
        self.portfolio_manager = portfolio_manager
        self.twrr = None
        self.daily_twrr = None
        self.monthly_twrr = None
        self.annual_twrr = None
        self._cash_flows = list(
            BaseAction.objects.filter(
                portfolio__portfolio_manager=self.portfolio_manager,
                datetime__date__lte=self.target_datetime,
                action_type__in=[
                    ActionTypeChoice.WITHDRAWAL,
                    ActionTypeChoice.DEPOSIT,
                    ActionTypeChoice.SECURITY_WITHDRAWAL,
                    ActionTypeChoice.SECURITY_DEPOSIT,
                    ActionTypeChoice.CHECKOUT_AND_WITHDRAWAL,
                ],
            ).select_related(
                'withdrawal',
                'deposit',
                'securitywithdrawal',
                'securitywithdrawal__security',
                'securitydeposit',
                'securitydeposit__security',
                'checkoutandwithdrawal',
                'checkoutandwithdrawal__receivable',
            )
        )
        receivables = Receivable.objects.filter(
            portfolio__portfolio_manager=self.portfolio_manager,
            datetime__date__lte=self.target_datetime,
        ).select_related('checkout_and_deposit', 'checkout_and_withdrawal')
        derivatives_security_changes = (
            SecurityChange.objects.filter(
                self.OPTION_QUERY_FILTER,
                portfolio__portfolio_manager=self.portfolio_manager,
                datetime__date__lte=self.target_datetime,
            )
            .select_related('security')
            .order_by('datetime')
        )
        stock_security_changes = (
            SecurityChange.objects.exclude(self.OPTION_QUERY_FILTER)
            .filter(
                portfolio__portfolio_manager=self.portfolio_manager,
                datetime__date__lte=self.target_datetime,
            )
            .select_related('security')
            .order_by('datetime')
        )
        balance_changes = BalanceChange.objects.filter(
            portfolio__portfolio_manager=self.portfolio_manager,
            datetime__date__lte=self.target_datetime,
        )
        unit_changes = UnitsChange.objects.filter(
            portfolio__portfolio_manager=self.portfolio_manager,
            datetime__date__lte=self.target_datetime,
        )
        derivatives_actions = self._get_derivative_actions()
        self.nav_calculator = PortfolioManagerNAVCalculator(
            portfolio_manager=self.portfolio_manager,
            receivables=receivables,
            stock_security_changes=stock_security_changes,
            derivative_changes=derivatives_security_changes,
            unit_changes=unit_changes,
            balance_changes=balance_changes,
            target_datetime=self.target_datetime,
            cash_flow_actions=self._cash_flows,
            derivatives_actions=derivatives_actions,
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
        self.start_datetime = first_action.datetime
        if self.target_datetime < self.start_datetime:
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
            start_date = self.start_datetime
        start_datetime = get_timezone_adjusted_max_datetime_of_a_date(start_date)
        end_total_nav = (
            self.nav_calculator.get_total_nav_minus_commission_for_a_datetime(
                self.target_datetime
            )
        )
        start_nav = self.nav_calculator.get_total_nav_minus_commission_for_a_datetime(
            start_datetime
        )
        net_cash_flow = self.nav_calculator.get_total_net_cash_flow(start_datetime)
        return end_total_nav - start_nav - net_cash_flow

    def _calculate_monthly_gain(self):
        one_month_ago = self.target_datetime.date() - datetime.timedelta(days=30)
        if self.start_datetime.date() > one_month_ago:
            return None
        return self._calculate_gain(one_month_ago)

    def _calculate_daily_gain(self):
        yesterday = self.target_datetime.date() - datetime.timedelta(days=1)
        if self.start_datetime.date() > yesterday:
            return None
        return self._calculate_gain(yesterday)

    def _calculate_annual_gain(self):
        one_year_ago = self.target_datetime.date() - datetime.timedelta(days=365)
        if self.start_datetime.date() > one_year_ago:
            return None
        return self._calculate_gain(one_year_ago)

    def _calculate_daily_twrr(self):
        yesterday = self.target_datetime.date() - datetime.timedelta(days=1)
        if self.start_datetime.date() > yesterday:
            return None
        return self._calculate_twrr(yesterday)

    def _calculate_monthly_twrr(self):
        one_month_ago = self.target_datetime.date() - datetime.timedelta(days=30)
        if self.start_datetime.date() > one_month_ago:
            return None
        return self._calculate_twrr(one_month_ago)

    def _calculate_annual_twrr(self):
        one_year_ago = self.target_datetime.date() - datetime.timedelta(days=365)
        if self.start_datetime.date() > one_year_ago:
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
            start_datetime = self.start_datetime
        else:
            start_datetime = get_timezone_adjusted_max_datetime_of_a_date(start_date)
            start_datetime = max(start_datetime, self.start_datetime)
        cash_flow_intervals = self._get_cash_flow_intervals(start_datetime)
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
    def _get_cash_flow_intervals(self, start_datetime):
        cash_flow_actions = list(
            filter(lambda x: x.datetime >= start_datetime, self._cash_flows)
        )
        merged_cash_flow_actions = []
        for item in cash_flow_actions:
            if (
                not merged_cash_flow_actions
                or merged_cash_flow_actions[-1][0].datetime != item.datetime
            ):
                merged_cash_flow_actions.append([item])
            else:
                merged_cash_flow_actions[-1].append(item)
        cash_flow_intervals = []

        if merged_cash_flow_actions:
            for i in range(len(merged_cash_flow_actions) - 1):
                cash_flow_intervals.append(
                    DateTimeAccurateCashFlowInterval(
                        {'portfolio__portfolio-manager': self.portfolio_manager},
                        merged_cash_flow_actions[i][0].datetime,
                        merged_cash_flow_actions[i + 1][0].datetime,
                        cash_flow_base_actions=cash_flow_actions,
                        nav_calculator=self.nav_calculator,
                    )
                )
            if self.target_datetime > merged_cash_flow_actions[-1][0].datetime:
                cash_flow_intervals.append(
                    DateTimeAccurateCashFlowInterval(
                        {'portfolio__portfolio-manager': self.portfolio_manager},
                        merged_cash_flow_actions[-1][0].datetime,
                        self.target_datetime,
                        cash_flow_base_actions=cash_flow_actions,
                        nav_calculator=self.nav_calculator,
                    )
                )
            if start_datetime < merged_cash_flow_actions[0][0].datetime:
                cash_flow_intervals = [
                    DateTimeAccurateCashFlowInterval(
                        {'portfolio__portfolio-manager': self.portfolio_manager},
                        start_datetime,
                        merged_cash_flow_actions[0][0].datetime,
                        cash_flow_base_actions=cash_flow_actions,
                        nav_calculator=self.nav_calculator,
                    )
                ] + cash_flow_intervals
        else:
            cash_flow_intervals = [
                DateTimeAccurateCashFlowInterval(
                    {'portfolio__portfolio-manager': self.portfolio_manager},
                    start_datetime,
                    self.target_datetime,
                    cash_flow_base_actions=cash_flow_actions,
                    nav_calculator=self.nav_calculator,
                )
            ]

        return cash_flow_intervals

    def _get_derivative_actions(self):
        common_filter = Q(
            portfolio__portfolio_manager=self.portfolio_manager,
            datetime__date__lte=self.target_datetime,
            security__security_type__in=OPTION_TYPES,
        )
        buys = Buy.objects.filter(common_filter)
        sales = Sale.objects.filter(common_filter)
        security_withdrawals = SecurityWithdrawal.objects.filter(common_filter)
        security_deposits = SecurityDeposit.objects.filter(common_filter)
        settlements = OptionSettlement.objects.filter(common_filter)
        actions = sorted(
            chain(buys, sales, security_withdrawals, security_deposits, settlements),
            key=attrgetter('datetime'),
        )
        return actions
