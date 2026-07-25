import logging
from bisect import bisect_left, bisect_right
from functools import cache
from itertools import chain
from operator import attrgetter

from django.db.models import Q, Sum, Min
from django.db.models.functions import TruncMinute
from django.utils.functional import cached_property

from actions.buys.models import Buy
from actions.cost_amendments.models import CostAmendment
from actions.models import ActionTypeChoice
from actions.models import BaseAction
from actions.option_settlements.models import OptionSettlement
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit
from actions.security_withdrawals.models import SecurityWithdrawal
from balance.models import BalanceChange
from portfolios.cash_flow_interval import (
    DateAccurateCashFlowInterval,
    DateTimeAccurateCashFlowInterval,
)
from portfolios.models.fiscal_year import PortfolioFiscalYear
from portfolios.nav_calculator.concrete_calculators import (
    PortfolioNAVCalculator,
    PortfolioManagerNAVCalculator,
)
from receivables.models import Receivable
from securities.analyzer.repository.mongo import (
    PortfolioSecurityAnalyzerMongoRepository,
)
from securities.exceptions import InvalidActionTypeForTargetSecurity
from securities.models import (
    SecurityChange,
)
from securities.models.security import OPTION_TYPES, SecurityTypeChoices
from securities.query_utils.options_query_utils import OptionQueryUtils
from securities.query_utils.stock_query_utils import StockQueryUtils
from securities.query_utils.stock_right_query_utils import StockRightQueryUtils
from securities.repository import SecurityRepository
from securities.security_aggregation import SecurityAggregation
from securities.utils import get_security_sales_dict_of_a_portfolio
from units.models import UnitsChange

logger = logging.getLogger('django')


class CalculationContext:
    OPTION_QUERY_FILTER = Q(security__security_type__in=OPTION_TYPES)

    def __init__(self, target_datetime, portfolio=None, portfolio_manager=None):
        assert (portfolio is None) != (
            portfolio_manager is None
        ), 'Either portfolio or portfolio_manager must be provided and cannot provide both'
        self._portfolio = portfolio
        self._portfolio_manager = portfolio_manager
        self.min_rehydration_datetime = None
        if self._portfolio:
            self.filter_kwargs = {'portfolio': self._portfolio}
            self.min_rehydration_datetime = (
                self._portfolio.get_min_rehydration_datetime()
            )
        else:
            self.filter_kwargs = {
                'portfolio__portfolio_manager': self._portfolio_manager
            }
        self.target_datetime = target_datetime

    @cached_property
    def cash_flow_actions(self):
        actions = list(
            BaseAction.objects.filter(
                datetime__lte=self.target_datetime,
                action_type__in=[
                    ActionTypeChoice.WITHDRAWAL,
                    ActionTypeChoice.DEPOSIT,
                    ActionTypeChoice.SECURITY_WITHDRAWAL,
                    ActionTypeChoice.SECURITY_DEPOSIT,
                    ActionTypeChoice.CHECKOUT_AND_WITHDRAWAL,
                    ActionTypeChoice.RECEIVABLE_TRANSFER,
                ],
                **self.filter_kwargs,
            )
            .order_by('datetime', 'id')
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
                'checkoutandwithdrawal__receivable__causal_action__receivabletransfer',
            )
        )
        for action in actions:
            if action.action_type in [
                ActionTypeChoice.SECURITY_WITHDRAWAL,
                ActionTypeChoice.SECURITY_DEPOSIT,
            ]:
                action.get_subclass_related_instance().security = (
                    SecurityRepository().get_by_id(
                        action.get_subclass_related_instance().security_id
                    )
                )
        return actions

    @cached_property
    def derivative_actions(self):
        if 'portfolio' in self.filter_kwargs:
            options = [
                sec
                for sec in self.owned_securities
                if sec.security_type in OPTION_TYPES
            ]
            return OptionQueryUtils.get_related_actions_for_a_portfolio(
                portfolio=self._portfolio,
                securities_with_trade_market=options,
                target_datetime=self.target_datetime,
            )

        common_filter = Q(
            **self.filter_kwargs,
            datetime__lte=self.target_datetime,
            security_type__in=OPTION_TYPES,
        )
        buys = Buy.objects.filter(common_filter)
        sales = Sale.objects.filter(common_filter)
        security_withdrawals = SecurityWithdrawal.objects.filter(common_filter)
        security_deposits = SecurityDeposit.objects.filter(common_filter)
        settlements = OptionSettlement.objects.filter(common_filter)
        cost_amendments = CostAmendment.objects.filter(common_filter)
        actions = sorted(
            chain(
                buys,
                sales,
                security_withdrawals,
                security_deposits,
                settlements,
                cost_amendments,
            ),
            key=attrgetter('datetime'),
        )
        return actions

    @cached_property
    def receivables(self):
        return list(
            Receivable.objects.filter(
                **self.filter_kwargs, datetime__lte=self.target_datetime
            ).prefetch_related(
                'checkout_and_deposit',
                'checkout_and_withdrawal',
                'causal_action',
                'causal_action__dps',
                'causal_action__stockrightdismissal',
                'causal_action__receivabletransfer',
            )
        )

    @cached_property
    def derivative_security_changes(self):
        aggregated_security_changes = list(
            SecurityChange.objects.filter(
                **self.filter_kwargs, datetime__lte=self.target_datetime
            )
            .filter(self.OPTION_QUERY_FILTER)
            .annotate(bucket=TruncMinute('datetime'))
            .values('security', 'bucket')
            .annotate(total=Sum('volume_change'), first_id=Min('id'))
        )
        sec_repo = SecurityRepository()
        return [
            SecurityChange(
                portfolio=None,
                datetime=item['bucket'],
                volume_change=item['total'],
                security=sec_repo.get_by_id(item['security']),
                is_tradable=True,
            )
            for item in aggregated_security_changes
        ]

    @cached_property
    def owned_securities(self):
        owned_securities_dict = (
            SecurityAggregation.get_traded_securities_for_a_datetime(
                datetime=self.target_datetime,
                filter_kwargs=self.filter_kwargs,
                include_sold=True,
            )
        )
        return SecurityRepository().get_many_by_enigma_id(owned_securities_dict.keys())

    @cached_property
    def stocks_security_changes(self):
        aggregated_security_changes = list(
            SecurityChange.objects.filter(
                **self.filter_kwargs, datetime__lte=self.target_datetime
            )
            .exclude(self.OPTION_QUERY_FILTER)
            .annotate(bucket=TruncMinute('datetime'))
            .values('security', 'bucket')
            .annotate(total=Sum('volume_change'), first_id=Min('id'))
        )
        sec_repo = SecurityRepository()
        return [
            SecurityChange(
                portfolio=None,
                datetime=item['bucket'],
                volume_change=item['total'],
                security=sec_repo.get_by_id(item['security']),
                is_tradable=True,
            )
            for item in aggregated_security_changes
        ]

    @cached_property
    def balance_changes(self):
        aggregated_balance_changes = list(
            BalanceChange.objects.filter(
                **self.filter_kwargs, datetime__lte=self.target_datetime
            )
            .annotate(bucket=TruncMinute('datetime'))
            .values('bucket')
            .annotate(total=Sum('change_amount'), first_id=Min('id'))
        )
        return [
            BalanceChange(
                portfolio=None,
                datetime=item['bucket'],
                change_amount=item['total'],
            )
            for item in aggregated_balance_changes
        ]

    @cached_property
    def unit_changes(self):
        return list(
            UnitsChange.objects.filter(
                **self.filter_kwargs,
                datetime__lte=self.target_datetime,
            )
        )

    @cached_property
    def security_sales_dict(self):
        return get_security_sales_dict_of_a_portfolio(
            **self.filter_kwargs,
            target_datetime=self.target_datetime,
        )

    @cached_property
    def fiscal_years(self):
        return PortfolioFiscalYear.objects.filter(
            **self.filter_kwargs,
        )

    @cached_property
    def portfolio_start_datetime(self):
        if not self._portfolio:
            return None
        first_action = self._portfolio.actions.first()
        if first_action:
            return first_action.datetime
        return self._portfolio.created

    @cached_property
    def _cash_flow_datetime_bucket_data(self):
        bucket_data = []
        current_datetime = None
        current_net_cash_flow = 0
        for cash_flow in self.cash_flow_actions:
            net_cash_flow = (
                cash_flow.get_subclass_related_instance().get_net_cash_flow()
            )
            if current_datetime != cash_flow.datetime:
                if current_datetime is not None:
                    bucket_data.append((current_datetime, current_net_cash_flow))
                current_datetime = cash_flow.datetime
                current_net_cash_flow = 0
            current_net_cash_flow += net_cash_flow
        if current_datetime is not None:
            bucket_data.append((current_datetime, current_net_cash_flow))
        return bucket_data

    @cached_property
    def _cash_flow_datetimes(self):
        return [
            bucket_datetime
            for bucket_datetime, _ in self._cash_flow_datetime_bucket_data
        ]

    @cached_property
    def _cash_flow_date_bucket_data(self):
        bucket_data = []
        current_date = None
        current_net_cash_flow = 0
        for cash_flow in self.cash_flow_actions:
            cash_flow_date = cash_flow.datetime.date()
            net_cash_flow = (
                cash_flow.get_subclass_related_instance().get_net_cash_flow()
            )
            if current_date != cash_flow_date:
                if current_date is not None:
                    bucket_data.append((current_date, current_net_cash_flow))
                current_date = cash_flow_date
                current_net_cash_flow = 0
            current_net_cash_flow += net_cash_flow
        if current_date is not None:
            bucket_data.append((current_date, current_net_cash_flow))
        return bucket_data

    @cached_property
    def _cash_flow_dates(self):
        return [bucket_date for bucket_date, _ in self._cash_flow_date_bucket_data]

    def get_datetime_accurate_cash_flow_intervals(
        self, start_datetime, target_datetime, nav_calculator
    ):
        left_index = bisect_left(self._cash_flow_datetimes, start_datetime)
        right_index = bisect_right(self._cash_flow_datetimes, target_datetime)
        relevant_bucket_data = self._cash_flow_datetime_bucket_data[
            left_index:right_index
        ]
        if not relevant_bucket_data:
            return [
                DateTimeAccurateCashFlowInterval(
                    start_datetime=start_datetime,
                    end_datetime=target_datetime,
                    nav_calculator=nav_calculator,
                )
            ]

        cash_flow_intervals = []
        for index in range(len(relevant_bucket_data) - 1):
            bucket_datetime, _ = relevant_bucket_data[index]
            next_bucket_datetime, next_bucket_net_cash_flow = relevant_bucket_data[
                index + 1
            ]
            cash_flow_intervals.append(
                DateTimeAccurateCashFlowInterval(
                    start_datetime=bucket_datetime,
                    end_datetime=next_bucket_datetime,
                    nav_calculator=nav_calculator,
                    net_cash_flow=next_bucket_net_cash_flow,
                )
            )

        last_bucket_datetime, _ = relevant_bucket_data[-1]
        if target_datetime > last_bucket_datetime:
            cash_flow_intervals.append(
                DateTimeAccurateCashFlowInterval(
                    start_datetime=last_bucket_datetime,
                    end_datetime=target_datetime,
                    nav_calculator=nav_calculator,
                )
            )
        if start_datetime < relevant_bucket_data[0][0]:
            cash_flow_intervals = [
                DateTimeAccurateCashFlowInterval(
                    start_datetime=start_datetime,
                    end_datetime=relevant_bucket_data[0][0],
                    nav_calculator=nav_calculator,
                    net_cash_flow=relevant_bucket_data[0][1],
                )
            ] + cash_flow_intervals

        return cash_flow_intervals

    def get_date_accurate_cash_flow_intervals(
        self, start_date, target_date, nav_calculator
    ):
        left_index = bisect_left(self._cash_flow_dates, start_date)
        right_index = bisect_right(self._cash_flow_dates, target_date)
        relevant_bucket_data = self._cash_flow_date_bucket_data[left_index:right_index]
        if not relevant_bucket_data:
            return [
                DateAccurateCashFlowInterval(
                    start_date=start_date,
                    end_date=target_date,
                    nav_calculator=nav_calculator,
                )
            ]

        cash_flow_intervals = []
        for index in range(len(relevant_bucket_data) - 1):
            bucket_date, _ = relevant_bucket_data[index]
            next_bucket_date, next_bucket_net_cash_flow = relevant_bucket_data[
                index + 1
            ]
            cash_flow_intervals.append(
                DateAccurateCashFlowInterval(
                    start_date=bucket_date,
                    end_date=next_bucket_date,
                    nav_calculator=nav_calculator,
                    net_cash_flow=next_bucket_net_cash_flow,
                )
            )

        if target_date > relevant_bucket_data[-1][0]:
            cash_flow_intervals.append(
                DateAccurateCashFlowInterval(
                    start_date=relevant_bucket_data[-1][0],
                    end_date=target_date,
                    nav_calculator=nav_calculator,
                )
            )
        if start_date < relevant_bucket_data[0][0]:
            cash_flow_intervals = [
                DateAccurateCashFlowInterval(
                    start_date=start_date,
                    end_date=relevant_bucket_data[0][0],
                    nav_calculator=nav_calculator,
                    net_cash_flow=relevant_bucket_data[0][1],
                )
            ] + cash_flow_intervals

        return cash_flow_intervals

    def get_actions_for_security(self, security):
        if security.security_type == SecurityTypeChoices.STOCK_RIGHT:
            return self._get_stock_right_action_map().get(security.id, [])
        if security.security_type in OPTION_TYPES:
            return self._get_option_action_map().get(security.id, [])
        return self._get_stock_action_map().get(security.id, [])

    @cache
    def _get_stock_action_map(self):
        stocks = [
            sec
            for sec in self.owned_securities
            if sec.security_type != SecurityTypeChoices.STOCK_RIGHT
            and sec.security_type not in OPTION_TYPES
        ]
        if not stocks or not self._portfolio:
            return {}
        return self._get_action_map(
            StockQueryUtils,
            StockQueryUtils.get_related_actions_for_a_portfolio(
                portfolio=self._portfolio,
                securities_with_trade_market=stocks,
                target_datetime=self.target_datetime,
            ),
        )

    @cache
    def _get_option_action_map(self):
        return self._get_action_map(OptionQueryUtils, self.derivative_actions)

    @cache
    def _get_stock_right_action_map(self):
        stock_rights = [
            sec
            for sec in self.owned_securities
            if sec.security_type == SecurityTypeChoices.STOCK_RIGHT
        ]
        if not stock_rights or not self._portfolio:
            return {}
        return self._get_action_map(
            StockRightQueryUtils,
            StockRightQueryUtils.get_related_actions_for_a_portfolio(
                portfolio=self._portfolio,
                securities_with_trade_market=stock_rights,
                target_datetime=self.target_datetime,
            ),
        )

    def _get_action_map(self, query_util, actions):
        security_map = {sec.id: sec for sec in self.owned_securities}
        action_map = {}
        for action in actions:
            try:
                security_attr = query_util.get_security_attr_of_action(action)
            except InvalidActionTypeForTargetSecurity:
                logger.warning('Invalid action for security performance %s', action)
                continue
            security = security_map.get(getattr(action, f'{security_attr}_id'))
            if not security:
                continue
            setattr(action, security_attr, security)
            action_map.setdefault(security.id, []).append(action)
        return action_map

    @cached_property
    def all_snapshots_of_a_portfolio(self):
        if not self._portfolio:
            return []
        return (
            PortfolioSecurityAnalyzerMongoRepository().get_all_snapshots_of_a_portfolio(
                max_datetime=self.target_datetime,
                portfolio=self._portfolio,
                min_rehydration_datetime=self.min_rehydration_datetime,
            )
        )

    @cached_property
    def nav_calculator(self):
        if self._portfolio:
            return PortfolioNAVCalculator(
                calculation_context=self,
                portfolio=self._portfolio,
            )
        return PortfolioManagerNAVCalculator(
            portfolio_manager=self._portfolio_manager,
            calculation_context=self,
        )
