import datetime
from functools import cache
from itertools import chain
from operator import attrgetter

from django.db.models import Q, Prefetch, Sum, Min
from django.db.models.functions import TruncMinute
from django.utils import timezone

from actions.buys.models import Buy
from actions.models import BaseAction, ActionTypeChoice
from actions.option_settlements.models import OptionSettlement
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit
from actions.security_withdrawals.models import SecurityWithdrawal
from balance.models import BalanceChange
from core.utils.time import (
    get_timezone_adjusted_max_datetime_of_a_date,
    get_timezone_adjusted_min_datetime_of_a_date,
)
from portfolios.cash_flow_interval import (
    DateTimeAccurateCashFlowInterval,
    DateAccurateCashFlowInterval,
)
from portfolios.models.fiscal_year import PortfolioFiscalYear
from portfolios.nav_calculator.concrete_calculators import PortfolioNAVCalculator
from receivables.models import Receivable
from securities.models import (
    SecurityChange,
    SecurityMarketChangeLog,
    SecurityWithTradeMarket,
)
from securities.models.security import OPTION_TYPES
from securities.security_aggregation import SecurityAggregation
from securities.utils import get_security_sales_dict_of_a_portfolio
from units.models import UnitsChange


class PortfolioPerformanceAnalyzer:
    OPTION_QUERY_FILTER = Q(security__security_type__in=OPTION_TYPES)

    def __init__(
        self,
        portfolio,
        target_date=None,
        derivative_actions=None,
        receivables=None,
        derivatives_security_changes=None,
        stock_security_changes=None,
        balance_changes=None,
        unit_changes=None,
        cash_flow_actions=None,
        security_sales_dict=None,
    ):
        self.portfolio = portfolio
        self.target_datetime = (
            target_date and get_timezone_adjusted_max_datetime_of_a_date(target_date)
        ) or timezone.now()
        self._cash_flows = cash_flow_actions or list(
            BaseAction.objects.filter(
                portfolio=self.portfolio,
                datetime__lte=self.target_datetime,
                action_type__in=[
                    ActionTypeChoice.WITHDRAWAL,
                    ActionTypeChoice.DEPOSIT,
                    ActionTypeChoice.SECURITY_WITHDRAWAL,
                    ActionTypeChoice.SECURITY_DEPOSIT,
                    ActionTypeChoice.CHECKOUT_AND_WITHDRAWAL,
                ],
            )
            .select_related(
                'withdrawal',
                'deposit',
                'securitywithdrawal',
                'securitywithdrawal__security',
                'securitywithdrawal__security__fund_detail',
                'securitywithdrawal__security__underwrite_detail',
                'securitydeposit',
                'securitydeposit__security',
                'securitydeposit__security__fund_detail',
                'securitydeposit__security__underwrite_detail',
                'checkoutandwithdrawal',
                'checkoutandwithdrawal__receivable',
                'checkoutandwithdrawal__receivable__causal_action',
                'checkoutandwithdrawal__receivable__causal_action__dps',
                'checkoutandwithdrawal__receivable__causal_action__stockrightdismissal',
            )
            .prefetch_related(
                Prefetch(
                    'securitydeposit__security__market_change_logs',
                    queryset=SecurityMarketChangeLog.objects.order_by(
                        'security_id', '-date'
                    ),
                    to_attr='trade_markets',
                ),
                Prefetch(
                    'securitywithdrawal__security__market_change_logs',
                    queryset=SecurityMarketChangeLog.objects.order_by(
                        'security_id', '-date'
                    ),
                    to_attr='trade_markets',
                ),
            )
        )
        for action in self._cash_flows:
            if action.action_type in [
                ActionTypeChoice.SECURITY_WITHDRAWAL,
                ActionTypeChoice.SECURITY_DEPOSIT,
            ]:
                action.get_subclass_related_instance().security.__class__ = (
                    SecurityWithTradeMarket
                )
        derivative_actions = derivative_actions or self._get_derivative_actions()
        receivables = receivables or Receivable.objects.filter(
            portfolio=self.portfolio, datetime__lte=self.target_datetime
        ).prefetch_related(
            'checkout_and_deposit',
            'checkout_and_withdrawal',
            'causal_action',
            'causal_action__dps',
            'causal_action__stockrightdismissal',
            'causal_action__receivabletransfer',
        )
        owned_securities_dict = (
            SecurityAggregation.get_traded_securities_for_a_datetime(
                datetime=self.target_datetime,
                filter_kwargs={'portfolio': self.portfolio},
                include_sold=True,
            )
        )
        self.owned_securities = list(
            SecurityWithTradeMarket.objects.filter(
                enigma_id__in=owned_securities_dict.keys()
            ).prefetch_related('underwrite_detail', 'fund_detail')
        )
        derivatives_security_changes = (
            derivatives_security_changes
            or self._initialize_derivative_security_changes()
        )
        stock_security_changes = (
            stock_security_changes or self._initialize_stocks_security_changes()
        )
        balance_changes = balance_changes or self._initialize_balance_changes()
        unit_changes = unit_changes or UnitsChange.objects.filter(
            portfolio=self.portfolio
        )
        self.security_sales_dict = security_sales_dict
        if self.security_sales_dict is None:
            self._prepare_security_sales_dict()
        self.nav_calculator = PortfolioNAVCalculator(
            portfolio=self.portfolio,
            receivables=receivables,
            derivative_changes=derivatives_security_changes,
            stock_security_changes=stock_security_changes,
            unit_changes=unit_changes,
            balance_changes=balance_changes,
            target_datetime=self.target_datetime,
            cash_flow_actions=self._cash_flows,
            derivatives_actions=derivative_actions,
            security_sales_dict=self.security_sales_dict,
            all_owned_securities_dict={
                sec.enigma_id: sec for sec in self.owned_securities
            },
        )
        self.nav_calculator.calculate_all()
        self.portfolio_start_datetime = None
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

        self._calculate_all()

    def _calculate_all(self):
        self.portfolio_start_datetime = self._get_portfolio_start_datetime()
        if self.target_datetime < self.portfolio_start_datetime:
            return
        self.portfolio_fiscal_year_calculation_start_date = (
            self._get_portfolio_fiscal_year_calculation_start_date(self.target_datetime)
        )
        self.average_capital = self._calculate_average_capital()

        self.twrr = self._calculate_twrr()
        self.daily_twrr = self._calculate_daily_twrr()
        self.monthly_twrr = self._calculate_monthly_twrr()
        self.annual_twrr = self._calculate_annual_twrr()
        self.fiscal_year_twrr = self._calculate_fiscal_year_twrr()

        self.mwrr = self._calculate_mwrr()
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
            start_date = self.portfolio_start_datetime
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
        if self.portfolio_start_datetime.date() > one_month_ago:
            return None
        return self._calculate_gain(one_month_ago)

    def _initialize_derivative_security_changes(self):
        aggregated_security_changes = list(
            SecurityChange.objects.filter(
                portfolio=self.portfolio, datetime__lte=self.target_datetime
            )
            .filter(self.OPTION_QUERY_FILTER)
            .annotate(bucket=TruncMinute('datetime'))
            .values('security', 'bucket')
            .annotate(total=Sum('volume_change'), first_id=Min('id'))
        )
        security_dict = {sec.id: sec for sec in self.owned_securities}
        return [
            SecurityChange(
                portfolio=self.portfolio,
                datetime=item['bucket'],
                volume_change=item['total'],
                security=security_dict[item['security']],
                is_tradable=True,
            )
            for item in aggregated_security_changes
        ]

    def _initialize_stocks_security_changes(self):
        aggregated_security_changes = list(
            SecurityChange.objects.filter(
                portfolio=self.portfolio, datetime__lte=self.target_datetime
            )
            .exclude(self.OPTION_QUERY_FILTER)
            .annotate(bucket=TruncMinute('datetime'))
            .values('security', 'bucket')
            .annotate(total=Sum('volume_change'), first_id=Min('id'))
        )
        security_dict = {sec.id: sec for sec in self.owned_securities}
        return [
            SecurityChange(
                portfolio=self.portfolio,
                datetime=item['bucket'],
                volume_change=item['total'],
                security=security_dict[item['security']],
                is_tradable=True,
            )
            for item in aggregated_security_changes
        ]

    def _initialize_balance_changes(self):
        aggregated_balance_changes = list(
            BalanceChange.objects.filter(
                portfolio=self.portfolio, datetime__lte=self.target_datetime
            )
            .annotate(bucket=TruncMinute('datetime'))
            .values('bucket')
            .annotate(total=Sum('change_amount'), first_id=Min('id'))
        )
        return [
            BalanceChange(
                portfolio=self.portfolio,
                datetime=item['bucket'],
                change_amount=item['total'],
            )
            for item in aggregated_balance_changes
        ]

    def _calculate_daily_gain(self):
        yesterday = self.target_datetime.date() - datetime.timedelta(days=1)
        if self.portfolio_start_datetime.date() > yesterday:
            return None
        return self._calculate_gain(yesterday)

    def _calculate_annual_gain(self):
        one_year_ago = self.target_datetime.date() - datetime.timedelta(days=365)
        if self.portfolio_start_datetime.date() > one_year_ago:
            return None
        return self._calculate_gain(one_year_ago)

    def _calculate_daily_twrr(self):
        yesterday = self.target_datetime.date() - datetime.timedelta(days=1)
        if self.portfolio_start_datetime.date() > yesterday:
            return None
        return self._calculate_twrr(yesterday)

    def _calculate_monthly_twrr(self):
        one_month_ago = self.target_datetime.date() - datetime.timedelta(days=30)
        if self.portfolio_start_datetime.date() > one_month_ago:
            return None
        return self._calculate_twrr(one_month_ago)

    def _calculate_annual_twrr(self):
        one_year_ago = self.target_datetime.date() - datetime.timedelta(days=365)
        if self.portfolio_start_datetime.date() > one_year_ago:
            return None
        return self._calculate_twrr(one_year_ago)

    def _calculate_daily_mwrr(self):
        yesterday = self.target_datetime.date() - datetime.timedelta(days=1)
        if self.portfolio_start_datetime.date() > yesterday:
            return None
        return self._calculate_mwrr(yesterday)

    def _calculate_monthly_mwrr(self):
        one_month_ago = self.target_datetime.date() - datetime.timedelta(days=30)
        if self.portfolio_start_datetime.date() > one_month_ago:
            return None
        return self._calculate_mwrr(one_month_ago)

    def _calculate_annual_mwrr(self):
        one_year_ago = self.target_datetime.date() - datetime.timedelta(days=365)
        if self.portfolio_start_datetime.date() > one_year_ago:
            return None
        return self._calculate_mwrr(one_year_ago)

    def _calculate_fiscal_year_mwrr(self):
        fiscal_year_start_date = self.portfolio_fiscal_year_calculation_start_date
        if (
            fiscal_year_start_date is None
            or self.portfolio_start_datetime.date() > fiscal_year_start_date
        ):
            return None

        return self._calculate_mwrr(fiscal_year_start_date)

    def _calculate_fiscal_year_twrr(self):
        fiscal_year_start_date = self.portfolio_fiscal_year_calculation_start_date

        if fiscal_year_start_date is None:
            return None
        return self._calculate_twrr(fiscal_year_start_date)

    def _calculate_fiscal_year_gain(self):
        fiscal_year_start_date = self.portfolio_fiscal_year_calculation_start_date
        if fiscal_year_start_date is None:
            return None
        return self._calculate_gain(fiscal_year_start_date)

    def _calculate_twrr(self, start_date=None):
        """
        for every cash flow(withdrawal or deposit) we have an interval, then TWRR formula is as follows:
            TWRR = (r1+1)*(r2+1)*.....*(rn+1) - 1
            ri = return rate of interval i
            ri formula is as follows:
               ri = (total_nav_at_end_of_interval - total_cash_flow_at_end_of_interval) / total_nav_at_start_of_interval
        """
        if not start_date:
            start_datetime = self.portfolio_start_datetime
        else:
            start_datetime = get_timezone_adjusted_max_datetime_of_a_date(start_date)
            start_datetime = max(start_datetime, self.portfolio_start_datetime)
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
                        {'portfolio': self.portfolio},
                        merged_cash_flow_actions[i][0].datetime,
                        merged_cash_flow_actions[i + 1][0].datetime,
                        cash_flow_base_actions=cash_flow_actions,
                        nav_calculator=self.nav_calculator,
                    )
                )
            if self.target_datetime > merged_cash_flow_actions[-1][0].datetime:
                cash_flow_intervals.append(
                    DateTimeAccurateCashFlowInterval(
                        {'portfolio': self.portfolio},
                        merged_cash_flow_actions[-1][0].datetime,
                        self.target_datetime,
                        cash_flow_base_actions=cash_flow_actions,
                        nav_calculator=self.nav_calculator,
                    )
                )
            if start_datetime < merged_cash_flow_actions[0][0].datetime:
                cash_flow_intervals = [
                    DateTimeAccurateCashFlowInterval(
                        {'portfolio': self.portfolio},
                        start_datetime,
                        merged_cash_flow_actions[0][0].datetime,
                        cash_flow_base_actions=cash_flow_actions,
                        nav_calculator=self.nav_calculator,
                    )
                ] + cash_flow_intervals
        else:
            cash_flow_intervals = [
                DateTimeAccurateCashFlowInterval(
                    {'portfolio': self.portfolio},
                    start_datetime,
                    self.target_datetime,
                    cash_flow_base_actions=cash_flow_actions,
                    nav_calculator=self.nav_calculator,
                )
            ]

        return cash_flow_intervals

    @cache
    def _get_cash_flow_intervals_date_accurate(self, start_date):
        cash_flows = list(
            filter(lambda x: x.datetime.date() >= start_date, self._cash_flows)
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
                        nav_calculator=self.nav_calculator,
                    )
                )
            if self.target_datetime.date() > cash_flow_dates[-1]:
                cash_flow_intervals.append(
                    DateAccurateCashFlowInterval(
                        {'portfolio': self.portfolio},
                        cash_flow_dates[-1],
                        self.target_datetime.date(),
                        base_actions_qs=cash_flows,
                        nav_calculator=self.nav_calculator,
                    )
                )
            if start_date < cash_flow_dates[0]:
                cash_flow_intervals = [
                    DateAccurateCashFlowInterval(
                        {'portfolio': self.portfolio},
                        start_date,
                        cash_flow_dates[0],
                        base_actions_qs=cash_flows,
                        nav_calculator=self.nav_calculator,
                    )
                ] + cash_flow_intervals
        else:
            cash_flow_intervals = [
                DateAccurateCashFlowInterval(
                    {'portfolio': self.portfolio},
                    start_date,
                    self.target_datetime.date(),
                    base_actions_qs=cash_flows,
                    nav_calculator=self.nav_calculator,
                )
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
            start_datetime = self.portfolio_start_datetime
        else:
            start_datetime = get_timezone_adjusted_min_datetime_of_a_date(start_date)
        total_net_cash_flow = self.nav_calculator.get_total_net_cash_flow(
            get_timezone_adjusted_min_datetime_of_a_date(
                start_datetime.date() + datetime.timedelta(days=1)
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

    def _get_portfolio_start_datetime(self, since=None):
        first_action = (
            self.portfolio.actions.filter(datetime__gte=since)
            .order_by('datetime')
            .first()
            if since
            else self.portfolio.actions.first()
        )
        if first_action:
            return first_action.datetime
        return self.portfolio.created

    def _get_portfolio_fiscal_year_calculation_start_date(self, target_datetime):
        target_fiscal_year = PortfolioFiscalYear.objects.filter(
            portfolio=self.portfolio,
            start_date__lte=target_datetime.date(),
            end_date__gte=target_datetime.date(),
        )
        if not target_fiscal_year:
            return None

        if self.portfolio_start_datetime.date() > target_fiscal_year.first().start_date:
            return self.portfolio_start_datetime.date()
        return target_fiscal_year.first().start_date

    def _get_derivative_actions(self):
        common_filter = Q(
            portfolio=self.portfolio,
            datetime__lte=self.target_datetime,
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

    def _calculate_average_capital(self):
        total_days = (
            self.target_datetime - self._get_portfolio_start_datetime()
        ).days + 1
        weighted_total_capital = 0
        for cash_flow in self._cash_flows:
            if cash_flow.datetime < self.target_datetime:
                weighted_total_capital += (
                    cash_flow.get_subclass_related_instance().get_net_cash_flow()
                    * ((self.target_datetime - cash_flow.datetime).days + 1)
                )
        return round(weighted_total_capital / total_days)

    def _prepare_security_sales_dict(self):
        if self.security_sales_dict is None:
            self.security_sales_dict = get_security_sales_dict_of_a_portfolio(
                portfolio=self.portfolio,
                target_datetime=self.target_datetime,
            )
