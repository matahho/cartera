import datetime
from dataclasses import fields

from django.db import models
from django.db.models import Prefetch
from django.utils.translation import gettext_lazy as _
from rest_framework.response import Response

from accounts.models import PortfolioManagerStatistics
from actions.models import BaseAction, ActionTypeChoice
from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from portfolios import statistics_management
from securities.models import SecurityMarketChangeLog, SecurityWithTradeMarket
from xtra.coin_and_usd_return_service import (
    CoinAndUSDReturnService,
    CoinAndUSDReturnData,
)
from xtra.market_indices_return_service import (
    MarketIndicesReturnService,
    AllMarketIndicesReturnData,
)


class ChartStatusChoices(models.TextChoices):
    UPDATED = ('updated', _('Updated'))
    NOT_UPDATED = ('not_updated', _('Not Updated'))
    NONE = ('none', _('None'))


class MarketIndexChartAPIMixin:
    def _get_baseline_date(self):
        raise NotImplementedError

    def _get_baseline_performance(self):
        raise NotImplementedError

    def _update_coin_usd_and_market_indices_in_serialized_data_instance(
        self,
        instance,
        market_indices_returns_of_a_period: AllMarketIndicesReturnData,
        market_indices_returns: AllMarketIndicesReturnData,
        coin_and_usd_returns_of_a_period: CoinAndUSDReturnData,
        coin_and_usd_returns: CoinAndUSDReturnData,
    ):
        market_indices_returns_field_names = [
            f.name for f in fields(AllMarketIndicesReturnData) if f.name != 'date'
        ]
        for field_name in market_indices_returns_field_names:
            instance[f'market_{field_name}'] = getattr(
                market_indices_returns, field_name
            )
            instance[f'market_{field_name}_of_period'] = getattr(
                market_indices_returns_of_a_period, field_name
            )

        # for the sake of compatibility with former data schema
        instance['market_index_return'] = getattr(
            market_indices_returns, 'overall_index_return'
        )
        instance['market_index_return_of_period'] = getattr(
            market_indices_returns_of_a_period, 'overall_index_return'
        )

        coin_and_usd_returns_field_names = [
            f.name for f in fields(CoinAndUSDReturnData) if f.name != 'date'
        ]
        for field_name in coin_and_usd_returns_field_names:
            instance[field_name] = getattr(coin_and_usd_returns, field_name)
            instance[f'{field_name}_of_period'] = getattr(
                coin_and_usd_returns_of_a_period, field_name
            )

    def list(self, request, *args, **kwargs):
        unfiltered_queryset = self.get_queryset()
        filtered_queryset = self.filter_queryset(unfiltered_queryset)
        first_performance = unfiltered_queryset[0] if unfiltered_queryset else None
        baseline_date = self._get_baseline_date()
        self.qs_list = list(filtered_queryset)
        self._populate_ptd_variables_with_side_effects(self.qs_list)
        chart_status = self.get_chart_status(unfiltered_qs=unfiltered_queryset)
        serializer = self.get_serializer(self.qs_list, many=True)
        serialized_data = serializer.data

        if serialized_data:
            first_performance_date = first_performance.date - datetime.timedelta(days=1)
            end_date = self.qs_list[-1].date

            market_indices_returns_of_a_period_dict = (
                MarketIndicesReturnService().get_return_of_a_period(
                    initial_date=baseline_date,
                    slice_start_date=baseline_date,
                    slice_end_date=end_date,
                )
            )
            market_indices_returns_dict = (
                MarketIndicesReturnService().get_return_of_a_period(
                    initial_date=first_performance_date,
                    slice_start_date=baseline_date,
                    slice_end_date=end_date,
                )
            )
            coin_and_usd_returns_of_a_period_dict = (
                CoinAndUSDReturnService().get_return_of_a_period(
                    initial_date=baseline_date,
                    slice_start_date=baseline_date,
                    slice_end_date=end_date,
                )
            )
            coin_and_usd_returns_dict = (
                CoinAndUSDReturnService().get_return_of_a_period(
                    initial_date=first_performance_date,
                    slice_start_date=baseline_date,
                    slice_end_date=end_date,
                )
            )

            for item in serialized_data:
                item_date = datetime.date.fromisoformat(item['date'])
                self._update_coin_usd_and_market_indices_in_serialized_data_instance(
                    instance=item,
                    market_indices_returns=market_indices_returns_dict.get(
                        item_date, AllMarketIndicesReturnData(date=item_date)
                    ),
                    market_indices_returns_of_a_period=market_indices_returns_of_a_period_dict.get(
                        item_date, AllMarketIndicesReturnData(date=item_date)
                    ),
                    coin_and_usd_returns=coin_and_usd_returns_dict.get(
                        item_date, CoinAndUSDReturnData(date=item_date)
                    ),
                    coin_and_usd_returns_of_a_period=coin_and_usd_returns_of_a_period_dict.get(
                        item_date, CoinAndUSDReturnData(date=item_date)
                    ),
                )
        response = Response(list(reversed(serialized_data)))
        response['X-Chart-Up-To-Date'] = chart_status.lower()

        for item in response.data:
            item.pop('modified', None)
        return response

    def get_chart_status(self, unfiltered_qs):
        for index in range(len(unfiltered_qs) - 1):
            if unfiltered_qs[index].modified > unfiltered_qs[index + 1].modified:
                return ChartStatusChoices.NOT_UPDATED
            if unfiltered_qs[index].date != unfiltered_qs[
                index + 1
            ].date - datetime.timedelta(days=1):
                return ChartStatusChoices.NOT_UPDATED

        recalculation_tasks_count = (
            statistics_management.get_portfolio_recalculation_dates_count(
                self.request.portfolio.uuid
            )
        )
        if recalculation_tasks_count != 0:
            return ChartStatusChoices.NOT_UPDATED

        if 'start_date' in self.request.query_params:
            return ChartStatusChoices.NONE
        return ChartStatusChoices.UPDATED

    def _populate_ptd_variables_with_side_effects(self, qs_list):
        if not qs_list:
            return
        if isinstance(qs_list[0], PortfolioManagerStatistics):
            return

        all_cash_flow_actions = self._get_all_cash_flow_actions()
        for action in all_cash_flow_actions:
            if action.action_type in [
                ActionTypeChoice.SECURITY_WITHDRAWAL,
                ActionTypeChoice.SECURITY_DEPOSIT,
            ]:
                action.get_subclass_related_instance().security.__class__ = (
                    SecurityWithTradeMarket
                )
        cash_flow_tuples = []
        for action in all_cash_flow_actions:
            cash_flow_tuples.append(
                (
                    action.datetime,
                    action.get_subclass_related_instance().get_net_cash_flow(),
                )
            )
        self._populate_average_capital_and_mwrr_of_period_with_side_effect(
            qs_list, cash_flow_tuples
        )

    def _get_all_cash_flow_actions(self):
        baseline_performance = self._get_baseline_performance()
        min_datetime = get_timezone_adjusted_max_datetime_of_a_date(
            baseline_performance.date
        )
        cash_flow_actions = list(
            BaseAction.objects.filter(
                portfolio=baseline_performance.portfolio,
                datetime__gt=min_datetime,
                action_type__in=[
                    ActionTypeChoice.WITHDRAWAL,
                    ActionTypeChoice.DEPOSIT,
                    ActionTypeChoice.SECURITY_WITHDRAWAL,
                    ActionTypeChoice.SECURITY_DEPOSIT,
                    ActionTypeChoice.CHECKOUT_AND_WITHDRAWAL,
                ],
            )
            .order_by('datetime')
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
                'checkoutandwithdrawal__receivable__causal_action',
                'checkoutandwithdrawal__receivable__causal_action__dps',
                'checkoutandwithdrawal__receivable__causal_action__stockrightdismissal',
                'checkoutandwithdrawal__receivable__causal_action__receivabletransfer',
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
        return list(cash_flow_actions)

    def _populate_average_capital_and_mwrr_of_period_with_side_effect(
        self, qs, cash_flow_tuples
    ):
        baseline_performance = self._get_baseline_performance()
        initial_nav = baseline_performance.total_nav_minus_commission
        start_date = qs[0].date

        current_s = 0  # Cumulative sum of net cash flows (S)
        current_t = 0  # Sum of (net_cash_flow * k), where k = days from start_date to cash_flow date (T)
        cf_idx = 0  # Pointer for cash_flow_tuples

        for item in qs:
            target_dt = get_timezone_adjusted_max_datetime_of_a_date(item.date)
            total_days = (target_dt.date() - start_date).days + 1

            # Include all cash flows <= target_dt
            while (
                cf_idx < len(cash_flow_tuples)
                and cash_flow_tuples[cf_idx][0] <= target_dt
            ):
                cf_date = cash_flow_tuples[cf_idx][0].date()
                k = (
                    cf_date - start_date
                ).days  # Days from start to this cash flow (0 if same day)
                amount = cash_flow_tuples[cf_idx][1]
                current_s += amount
                current_t += amount * k
                cf_idx += 1

            item.average_capital_of_period = int(
                initial_nav + current_s - round(current_t / total_days)
            )
            item.net_cash_flow_of_period = current_s
            item.mwrr_of_period = item.mwrr_of_period = (
                (
                    item.total_nav_minus_commission
                    - baseline_performance.total_nav_minus_commission
                    - item.net_cash_flow_of_period
                )
                / item.average_capital_of_period
                if item.average_capital_of_period != 0
                else 0
            )
