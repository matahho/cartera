import inspect
import logging
import time
from concurrent.futures import ThreadPoolExecutor
from itertools import chain
from operator import attrgetter

from django.db import close_old_connections, connection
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
from receivables.models import Receivable
from securities.models import (
    SecurityChange,
)
from securities.models.security import OPTION_TYPES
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
        if self._portfolio:
            self.filter_kwargs = {'portfolio': self._portfolio}
        else:
            self.filter_kwargs = {
                'portfolio__portfolio_manager': self._portfolio_manager
            }
        self.target_datetime = target_datetime
        self._pre_loaded = False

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
                ],
                **self.filter_kwargs,
            ).select_related(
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
            filter_kwargs = {'re_portfolio': self._portfolio}
        else:
            filter_kwargs = self.filter_kwargs
        common_filter = Q(
            **filter_kwargs,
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
        security_dict = {sec.id: sec for sec in self.owned_securities}
        return [
            SecurityChange(
                portfolio=None,
                datetime=item['bucket'],
                volume_change=item['total'],
                security=security_dict[item['security']],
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
        security_dict = {sec.id: sec for sec in self.owned_securities}
        return [
            SecurityChange(
                portfolio=None,
                datetime=item['bucket'],
                volume_change=item['total'],
                security=security_dict[item['security']],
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

    def preload_sync(self):
        if self._pre_loaded:
            return

        prop_names = self._get_cached_property_names()

        for name in prop_names:
            getattr(self, name)

    @classmethod
    def _get_cached_property_names(cls):
        return [
            name
            for name, attr in inspect.getmembers(cls)
            if isinstance(attr, cached_property)
        ]

    def preload_async(self):
        if self._pre_loaded:
            return
        prop_names = self._get_cached_property_names()

        if not prop_names:
            return

        def compute_property(name: str):
            close_old_connections()
            start = time.perf_counter()
            try:
                descriptor = getattr(type(self), name)
                compute_func = descriptor.func

                prop_value = compute_func(self)
                return name, prop_value

            finally:
                connection.close()
                end = time.perf_counter()
                logger.info(f'{name} ended at {end:.3f}s (took: {end-start:.3f}s)')

        with ThreadPoolExecutor(max_workers=len(prop_names)) as executor:
            futures = {
                executor.submit(compute_property, name): name for name in prop_names
            }

            for future in futures:
                name, value = future.result()
                self.__dict__[name] = value
