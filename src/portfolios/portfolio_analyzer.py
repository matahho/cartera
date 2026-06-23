import datetime
from functools import cache

from django.db.models import Q
from django.utils import timezone

from core.utils.time import (
    get_timezone_adjusted_max_datetime_of_a_date,
    get_timezone_adjusted_min_datetime_of_a_date,
)
from portfolios.cash_flow_interval import (
    DateTimeAccurateCashFlowInterval,
    DateAccurateCashFlowInterval,
)
from portfolios.calculation_contexts.portfolio_calculation_context import (
    CalculationContext,
)
from securities.models.security import OPTION_TYPES


class PortfolioPerformanceAnalyzer:
    OPTION_QUERY_FILTER = Q(security__security_type__in=OPTION_TYPES)

    def __init__(
        self,
        portfolio,
        target_date=None,
        calculation_context=None,
    ):
        self.portfolio = portfolio
        self.target_datetime = (
            target_date and get_timezone_adjusted_max_datetime_of_a_date(target_date)
        ) or timezone.now()
        self._calculation_context = calculation_context or CalculationContext(
            portfolio=self.portfolio, target_datetime=self.target_datetime
        )
        self.nav_components = (
            self._calculation_context.nav_calculator.calculate_all_for_a_datetime(
                self.target_datetime
            )
        )
        self.portfolio_fiscal_year_calculation_start_date = None
        self.average_capital = None

        self.twrr = None
        self.daily_twrr = None
        self.monthly_twrr = None
        self.annual_twrr = None
        self.fiscal_year_twrr = None

        self.mwrr = None
        self.monthly_mwrr = None
        self.annual_mwrr = None
        self.daily_mwrr = None
        self.fiscal_year_mwrr = None

        self.gain = None
        self.daily_gain = None
        self.monthly_gain = None
        self.annual_gain = None
        self.fiscal_year_gain = None

    def calculate_all(self):
        if self.target_datetime < self._calculation_context.portfolio_start_datetime:
            return
        self.portfolio_fiscal_year_calculation_start_date = (
            self._get_portfolio_fiscal_year_calculation_start_date(self.target_datetime)
        )
        self.average_capital = self.calculate_average_capital()

        self.twrr = self.calculate_twrr()
        self.daily_twrr = self._calculate_daily_twrr()
        self.monthly_twrr = self._calculate_monthly_twrr()
        self.annual_twrr = self._calculate_annual_twrr()
        self.fiscal_year_twrr = self._calculate_fiscal_year_twrr()

        self.mwrr = self.calculate_mwrr()
        self.daily_mwrr = self._calculate_daily_mwrr()
        self.monthly_mwrr = self._calculate_monthly_mwrr()
        self.annual_mwrr = self._calculate_annual_mwrr()
        self.fiscal_year_mwrr = self._calculate_fiscal_year_mwrr()

        self.gain = self._calculate_gain()
        self.daily_gain = self._calculate_daily_gain()
        self.monthly_gain = self._calculate_monthly_gain()
        self.annual_gain = self._calculate_annual_gain()
        self.fiscal_year_gain = self._calculate_fiscal_year_gain()

    def _calculate_gain(self, start_date=None):
        if not start_date:
            start_date = self._calculation_context.portfolio_start_datetime
        start_datetime = get_timezone_adjusted_max_datetime_of_a_date(start_date)
        end_total_nav = self._calculation_context.nav_calculator.get_total_nav_minus_commission_for_a_datetime(
            self.target_datetime
        )
        start_nav = self._calculation_context.nav_calculator.get_total_nav_minus_commission_for_a_datetime(
            start_datetime
        )
        net_cash_flow = (
            self._calculation_context.nav_calculator.get_total_net_cash_flow(
                start_datetime, self.target_datetime
            )
        )
        return end_total_nav - start_nav - net_cash_flow

    def _calculate_monthly_gain(self):
        one_month_ago = self.target_datetime.date() - datetime.timedelta(days=30)
        if self._calculation_context.portfolio_start_datetime.date() > one_month_ago:
            return None
        return self._calculate_gain(one_month_ago)

    def _calculate_daily_gain(self):
        yesterday = self.target_datetime.date() - datetime.timedelta(days=1)
        if self._calculation_context.portfolio_start_datetime.date() > yesterday:
            return None
        return self._calculate_gain(yesterday)

    def _calculate_annual_gain(self):
        one_year_ago = self.target_datetime.date() - datetime.timedelta(days=365)
        if self._calculation_context.portfolio_start_datetime.date() > one_year_ago:
            return None
        return self._calculate_gain(one_year_ago)

    def _calculate_daily_twrr(self):
        yesterday = self.target_datetime.date() - datetime.timedelta(days=1)
        if self._calculation_context.portfolio_start_datetime.date() > yesterday:
            return None
        return self.calculate_twrr(yesterday)

    def _calculate_monthly_twrr(self):
        one_month_ago = self.target_datetime.date() - datetime.timedelta(days=30)
        if self._calculation_context.portfolio_start_datetime.date() > one_month_ago:
            return None
        return self.calculate_twrr(one_month_ago)

    def _calculate_annual_twrr(self):
        one_year_ago = self.target_datetime.date() - datetime.timedelta(days=365)
        if self._calculation_context.portfolio_start_datetime.date() > one_year_ago:
            return None
        return self.calculate_twrr(one_year_ago)

    def _calculate_daily_mwrr(self):
        yesterday = self.target_datetime.date() - datetime.timedelta(days=1)
        if self._calculation_context.portfolio_start_datetime.date() > yesterday:
            return None
        return self.calculate_mwrr(yesterday)

    def _calculate_monthly_mwrr(self):
        one_month_ago = self.target_datetime.date() - datetime.timedelta(days=30)
        if self._calculation_context.portfolio_start_datetime.date() > one_month_ago:
            return None
        return self.calculate_mwrr(one_month_ago)

    def _calculate_annual_mwrr(self):
        one_year_ago = self.target_datetime.date() - datetime.timedelta(days=365)
        if self._calculation_context.portfolio_start_datetime.date() > one_year_ago:
            return None
        return self.calculate_mwrr(one_year_ago)

    def _calculate_fiscal_year_mwrr(self):
        fiscal_year_start_date = self.portfolio_fiscal_year_calculation_start_date
        if (
            fiscal_year_start_date is None
            or self._calculation_context.portfolio_start_datetime.date()
            > fiscal_year_start_date
        ):
            return None

        return self.calculate_mwrr(fiscal_year_start_date)

    def _calculate_fiscal_year_twrr(self):
        fiscal_year_start_date = self.portfolio_fiscal_year_calculation_start_date

        if fiscal_year_start_date is None:
            return None
        return self.calculate_twrr(fiscal_year_start_date)

    def _calculate_fiscal_year_gain(self):
        fiscal_year_start_date = self.portfolio_fiscal_year_calculation_start_date
        if fiscal_year_start_date is None:
            return None
        return self._calculate_gain(fiscal_year_start_date)

    def calculate_twrr(self, start_date=None):
        """
        for every cash flow(withdrawal or deposit) we have an interval, then TWRR formula is as follows:
            TWRR = (r1+1)*(r2+1)*.....*(rn+1) - 1
            ri = return rate of interval i
            ri formula is as follows:
               ri = (total_nav_at_end_of_interval - total_cash_flow_at_end_of_interval) / total_nav_at_start_of_interval
        """
        if not start_date:
            start_datetime = self._calculation_context.portfolio_start_datetime
        else:
            start_datetime = get_timezone_adjusted_max_datetime_of_a_date(start_date)
            start_datetime = max(
                start_datetime, self._calculation_context.portfolio_start_datetime
            )
        cash_flow_intervals = self._get_cash_flow_intervals_datetime_accurate(
            start_datetime
        )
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
    def _get_cash_flow_intervals_datetime_accurate(self, start_datetime):
        cash_flow_actions = list(
            filter(
                lambda x: start_datetime <= x.datetime <= self.target_datetime,
                self._calculation_context.cash_flow_actions,
            )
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
                        {'portfolio': self.portfolio},
                        merged_cash_flow_actions[i][0].datetime,
                        merged_cash_flow_actions[i + 1][0].datetime,
                        cash_flow_base_actions=cash_flow_actions,
                        nav_calculator=self._calculation_context.nav_calculator,
                    )
                )
            if self.target_datetime > merged_cash_flow_actions[-1][0].datetime:
                cash_flow_intervals.append(
                    DateTimeAccurateCashFlowInterval(
                        {'portfolio': self.portfolio},
                        merged_cash_flow_actions[-1][0].datetime,
                        self.target_datetime,
                        cash_flow_base_actions=cash_flow_actions,
                        nav_calculator=self._calculation_context.nav_calculator,
                    )
                )
            if start_datetime < merged_cash_flow_actions[0][0].datetime:
                cash_flow_intervals = [
                    DateTimeAccurateCashFlowInterval(
                        {'portfolio': self.portfolio},
                        start_datetime,
                        merged_cash_flow_actions[0][0].datetime,
                        cash_flow_base_actions=cash_flow_actions,
                        nav_calculator=self._calculation_context.nav_calculator,
                    )
                ] + cash_flow_intervals
        else:
            cash_flow_intervals = [
                DateTimeAccurateCashFlowInterval(
                    {'portfolio': self.portfolio},
                    start_datetime,
                    self.target_datetime,
                    cash_flow_base_actions=cash_flow_actions,
                    nav_calculator=self._calculation_context.nav_calculator,
                )
            ]

        return cash_flow_intervals

    @cache
    def _get_cash_flow_intervals_date_accurate(self, start_date):
        cash_flows = list(
            filter(
                lambda x: start_date
                <= x.datetime.date()
                <= self.target_datetime.date(),
                self._calculation_context.cash_flow_actions,
            )
        )
        cash_flow_dates = set([cash_flow.datetime.date() for cash_flow in cash_flows])
        cash_flow_dates = sorted([*cash_flow_dates])
        cash_flow_intervals = []

        if cash_flow_dates:
            for i in range(len(cash_flow_dates) - 1):
                cash_flow_intervals.append(
                    DateAccurateCashFlowInterval(
                        {'portfolio': self.portfolio},
                        cash_flow_dates[i],
                        cash_flow_dates[i + 1],
                        base_actions_qs=cash_flows,
                        nav_calculator=self._calculation_context.nav_calculator,
                    )
                )
            if self.target_datetime.date() > cash_flow_dates[-1]:
                cash_flow_intervals.append(
                    DateAccurateCashFlowInterval(
                        {'portfolio': self.portfolio},
                        cash_flow_dates[-1],
                        self.target_datetime.date(),
                        base_actions_qs=cash_flows,
                        nav_calculator=self._calculation_context.nav_calculator,
                    )
                )
            if start_date < cash_flow_dates[0]:
                cash_flow_intervals = [
                    DateAccurateCashFlowInterval(
                        {'portfolio': self.portfolio},
                        start_date,
                        cash_flow_dates[0],
                        base_actions_qs=cash_flows,
                        nav_calculator=self._calculation_context.nav_calculator,
                    )
                ] + cash_flow_intervals
        else:
            cash_flow_intervals = [
                DateAccurateCashFlowInterval(
                    {'portfolio': self.portfolio},
                    start_date,
                    self.target_datetime.date(),
                    base_actions_qs=cash_flows,
                    nav_calculator=self._calculation_context.nav_calculator,
                )
            ]

        return cash_flow_intervals

    def calculate_mwrr(self, start_date=None):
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
            start_datetime = self._calculation_context.portfolio_start_datetime
        else:
            start_datetime = get_timezone_adjusted_min_datetime_of_a_date(start_date)
        total_net_cash_flow = (
            self._calculation_context.nav_calculator.get_total_net_cash_flow(
                get_timezone_adjusted_min_datetime_of_a_date(
                    start_datetime.date() + datetime.timedelta(days=1)
                ),
                self.target_datetime,
            )
        )
        cash_flow_intervals = self._get_cash_flow_intervals_date_accurate(
            start_datetime.date()
        )
        if not cash_flow_intervals:
            return None
        total_net_money_weighted_cash_flow = 0
        total_days = (self.target_datetime - start_datetime).days
        if total_days <= 0:
            return None
        for cash_flow_interval in cash_flow_intervals:
            net_money_weighted_cash_flow = (
                cash_flow_interval.net_cash_flow
                * (self.target_datetime.date() - cash_flow_interval.end_date).days
                / total_days
            )
            total_net_money_weighted_cash_flow += net_money_weighted_cash_flow

        start_of_interval_nav_plus_cash_flow = (
            cash_flow_intervals[0].get_start_of_interval_total_nav_minus_commission()
            + total_net_money_weighted_cash_flow
        )

        if start_of_interval_nav_plus_cash_flow == 0:
            return None

        mwrr = (
            cash_flow_intervals[-1].get_end_of_interval_total_nav_minus_commission()
            - cash_flow_intervals[0].get_start_of_interval_total_nav_minus_commission()
            - total_net_cash_flow
        ) / (start_of_interval_nav_plus_cash_flow)
        return mwrr

    def _get_portfolio_fiscal_year_calculation_start_date(self, target_datetime):
        target_fiscal_year = next(
            filter(
                lambda x: x.start_date <= target_datetime.date() <= x.end_date,
                self._calculation_context.fiscal_years,
            ),
            None,
        )
        if not target_fiscal_year:
            return None

        if (
            self._calculation_context.portfolio_start_datetime.date()
            > target_fiscal_year.start_date
        ):
            return self._calculation_context.portfolio_start_datetime.date()
        return target_fiscal_year.start_date

    def calculate_average_capital(self):
        total_days = (
            self.target_datetime - self._calculation_context.portfolio_start_datetime
        ).days + 1
        weighted_total_capital = 0
        for cash_flow in self._calculation_context.cash_flow_actions:
            if cash_flow.datetime < self.target_datetime:
                weighted_total_capital += (
                    cash_flow.get_subclass_related_instance().get_net_cash_flow()
                    * ((self.target_datetime - cash_flow.datetime).days + 1)
                )
        return round(weighted_total_capital / total_days)
