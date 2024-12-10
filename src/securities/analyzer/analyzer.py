import datetime
import zoneinfo

from actions.capital_raise.models import CapitalRaise
from actions.models import BaseAction
from actions.sales.models import Sale
from securities.analyzer.repository.mongo import SecurityAnalyzerMongoRepository
from securities.analyzer.strategies.option_strategy import OptionStrategy
from securities.analyzer.strategies.security_strategy import SecurityStrategy
from securities.analyzer.strategies.stock_right_strategy import StockRightStrategy
from securities.models import Security, SecurityChange, SecurityAggregation
from securities.models.security import SecurityTypeChoices
from securities.price_v2 import Price
from securities.utils import get_original_security_of_a_stock_right


class SecurityAnalyzer:
    STRATEGY_MAP = {
        SecurityTypeChoices.STOCK_RIGHT: StockRightStrategy,
        SecurityTypeChoices.OPTION: OptionStrategy,
        SecurityTypeChoices.INSURER_OPTION: OptionStrategy,
        'default': SecurityStrategy,
    }

    def __init__(
        self,
        target_datetime,
        security,
        filter_kwargs,
        security_changes=None,
        base_actions_qs=None,
    ):
        self._base_actions_qs = base_actions_qs and list(base_actions_qs)
        self._security_performance_strategy = None
        self.target_datetime = target_datetime
        self.security = security
        self.filter_kwargs = filter_kwargs
        self.snapshot: SecurityAnalyzer | None = None
        self._new_open_position_after_snapshot = False
        self.security_changes = security_changes
        self.cost = None
        self.sold_value = None
        self.sold_volume = None
        self.volume = None
        self.last_opened_position_datetime = None
        (
            self.sold_value_since_start,
            self.sold_volume_since_start,
        ) = (
            None,
            None,
        )

    def calculate_all(self):
        self._prepare_snapshot()
        if (
            self.snapshot.target_datetime
            and self.snapshot.target_datetime.date() == self.target_datetime.date()
        ):
            self.cost = self.snapshot.cost
            self.sold_volume = self.snapshot.sold_volume
            self.sold_value = self.snapshot.sold_value
            self.volume = self.snapshot.volume
            self.sold_value_since_start = self.snapshot.sold_value_since_start
            self.sold_volume_since_start = self.snapshot.sold_volume_since_start
            self.last_opened_position_datetime = (
                self.snapshot.last_opened_position_datetime
            )
            return
        self._prepare_security_changes()
        self._prepare_performance_strategy()
        (
            sold_value_since_last_snapshot,
            sold_volume_since_last_snapshot,
        ) = self._calculate_sold_value_and_volume_since_last_snapshot()
        self.sold_value_since_start = (
            self.snapshot.sold_value_since_start + sold_value_since_last_snapshot
        )
        self.sold_volume_since_start = (
            self.snapshot.sold_volume_since_start + sold_volume_since_last_snapshot
        )
        self.last_opened_position_datetime = (
            self._get_last_opened_position_on_security_datetime()
        )
        start_datetime = (
            self.last_opened_position_datetime
            if self._new_open_position_after_snapshot
            else self.snapshot.target_datetime
        )
        actions = self._security_performance_strategy.get_queryset(
            start_datetime=start_datetime
        )
        security_performance_visitor = (
            self._security_performance_strategy.get_performance_visitor()
        )

        for action in actions:
            action.accept(security_performance_visitor)

        self.cost = security_performance_visitor.cost
        self.sold_volume = security_performance_visitor.sold_volume
        self.sold_value = security_performance_visitor.sold_value
        self.volume = security_performance_visitor.volume
        if not self._new_open_position_after_snapshot:
            self.cost += self.snapshot.cost
            self.sold_volume += self.snapshot.sold_volume
            self.sold_value += self.snapshot.sold_value
            self.volume += self.snapshot.volume

        SecurityAnalyzerMongoRepository().save(self)

    def _get_last_opened_position_on_security_datetime(self):
        if self.security.security_type == SecurityTypeChoices.STOCK_RIGHT:
            return self._get_stock_right_last_opened_position_on_security_datetime()

        last_buy_security_changes = list()
        owned_shares_count = self.snapshot.volume
        capital_raises = CapitalRaise.objects.filter(
            security=self.security,
            datetime__lte=self.target_datetime,
            **self._get_filter_kwargs_after_latest_snapshot(),
        ).select_related('security')
        security_changes = list(
            sorted([*self.security_changes, *capital_raises], key=lambda x: x.datetime)
        )
        for security_change in security_changes:
            if (
                security_change.security_id != self.security.id
                or security_change.datetime > self.target_datetime
                or (
                    self.snapshot.target_datetime
                    and security_change.datetime <= self.snapshot.target_datetime
                )
            ):
                continue
            if isinstance(security_change, CapitalRaise):
                owned_shares_count *= (
                    1 + security_change.get_internal_capital_raise_rate()
                )
                owned_shares_count = int(owned_shares_count)
            else:
                owned_shares_count += security_change.volume_change
                owned_shares_count = int(owned_shares_count)
                last_buy_security_changes.append(security_change)
            if owned_shares_count == 0:
                self._new_open_position_after_snapshot = True
                last_buy_security_changes.clear()

        if (
            not self._new_open_position_after_snapshot
            and self.snapshot.last_opened_position_datetime
        ):
            return self.snapshot.last_opened_position_datetime
        if not last_buy_security_changes:
            return None
        self._new_open_position_after_snapshot = True
        return last_buy_security_changes[0].datetime

    def _get_stock_right_last_opened_position_on_security_datetime(self):
        last_buy_security_changes = list()
        owned_shares_count = self.snapshot.volume
        original_security = get_original_security_of_a_stock_right(
            security=self.security
        )
        capital_raises = CapitalRaise.objects.filter(
            security=original_security,
            datetime__lte=self.target_datetime,
            **self._get_filter_kwargs_after_latest_snapshot(),
        )
        security_changes = list(
            sorted([*self.security_changes, *capital_raises], key=lambda x: x.datetime)
        )
        for security_change in security_changes:
            if security_change.datetime > self.target_datetime or (
                (
                    self.snapshot.target_datetime
                    and security_change.datetime <= self.snapshot.target_datetime
                )
            ):
                continue
            if isinstance(security_change, CapitalRaise):
                owned_shares_count *= (
                    1 + security_change.get_external_capital_raise_rate()
                )
                owned_shares_count = int(owned_shares_count)
                last_buy_security_changes.append(security_change)
            else:
                if security_change.security_id != self.security.id:
                    continue
                owned_shares_count += security_change.volume_change
                last_buy_security_changes.append(security_change)
            if owned_shares_count == 0:
                self._new_open_position_after_snapshot = True
                last_buy_security_changes.clear()

        if (
            not self._new_open_position_after_snapshot
            and self.snapshot.last_opened_position_datetime
        ):
            return self.snapshot.last_opened_position_datetime

        if not last_buy_security_changes:
            return
        self._new_open_position_after_snapshot = True
        return last_buy_security_changes[0].datetime

    @property
    def value(self):
        price = Price()
        return self.volume * (
            price.get_price_of_security_for_a_date(
                self.security.enigma_id, self.target_datetime.date()
            )
            or Security.SECURITY_NOMINAL_PRICE
        )

    def _get_strategy_class(self, security):
        return self.STRATEGY_MAP.get(security.security_type, SecurityStrategy)

    def _calculate_sold_value_and_volume_since_last_snapshot(self):
        sales = Sale.objects.filter(
            id__in=[
                security_change.action_id for security_change in self.security_changes
            ],
            **self._get_filter_kwargs_after_latest_snapshot(),
        )
        sold_value = 0
        sold_volume = 0
        for sale in sales:
            sold_value += sale.total_value
            sold_volume += sale.volume
        return sold_value, sold_volume

    def _prepare_snapshot(self):
        if not self.snapshot:
            self.snapshot = self._get_latest_snapshot()

    def _prepare_security_changes(self):
        if not self.security_changes:
            self.security_changes = SecurityChange.objects.filter(
                security=self.security,
                datetime__lte=self.target_datetime,
                **self._get_filter_kwargs_after_latest_snapshot(),
            ).order_by('datetime')

    def _prepare_performance_strategy(self):
        if not self._security_performance_strategy:
            if not self.snapshot.target_datetime:
                base_action_subset = self._base_actions_qs
            else:
                base_action_subset = (
                    list(
                        filter(
                            lambda x: x.datetime > self.snapshot.target_datetime,
                            self._base_actions_qs,
                        )
                    )
                    if self._base_actions_qs
                    else None
                )
            self._security_performance_strategy = self._get_strategy_class(
                self.security
            )(
                filter_kwargs=self._get_filter_kwargs_after_latest_snapshot(),
                target_datetime=self.target_datetime,
                security=self.security,
                actions=base_action_subset,
            )

    def _get_latest_snapshot(self):
        actions_before_target_datetime = (
            list(
                filter(
                    lambda item: item.datetime <= self.target_datetime,
                    self._base_actions_qs,
                )
            )
            if self._base_actions_qs
            else None
        )
        if actions_before_target_datetime:
            min_rehydration_datetime = max(
                actions_before_target_datetime, key=lambda x: x.datetime
            ).created
        else:
            latest_action = (
                BaseAction.objects.filter(
                    **self.filter_kwargs, datetime__lte=self.target_datetime
                )
                .order_by('-created')
                .first()
            )
            if latest_action:
                min_rehydration_datetime = latest_action.created
            else:
                min_rehydration_datetime = datetime.datetime(
                    1, 1, 1, 0, 0, 0, tzinfo=zoneinfo.ZoneInfo('Asia/Tehran')
                )
        if 'portfolio' in self.filter_kwargs:
            # TODO this happens in case of action deletion, refactor this in order that this class
            #  does not depend on security aggregation
            security_aggregation = SecurityAggregation.objects.filter(
                security=self.security, portfolio=self.filter_kwargs['portfolio']
            ).first()
            if security_aggregation:
                min_rehydration_datetime = max(
                    [min_rehydration_datetime, security_aggregation.modified]
                )
        snapshot = SecurityAnalyzerMongoRepository().get_latest_snapshot(
            security=self.security,
            max_datetime=self.target_datetime,
            min_rehydration_datetime=min_rehydration_datetime,
            filter_kwargs=self.filter_kwargs,
        )
        return snapshot or self._get_empty_snapshot()

    def _get_empty_snapshot(self):
        analyzer = SecurityAnalyzer(
            security=self.security,
            target_datetime=None,
            filter_kwargs=None,
            security_changes=None,
            base_actions_qs=None,
        )
        analyzer.sold_volume = 0
        analyzer.sold_value = 0
        analyzer.cost = 0
        analyzer.sold_value_since_start = 0
        analyzer.sold_volume_since_start = 0
        analyzer.volume = 0
        analyzer.last_opened_position_datetime = None
        return analyzer

    def _get_filter_kwargs_after_latest_snapshot(self):
        if self.snapshot.target_datetime:
            return {**self.filter_kwargs, 'datetime__gt': self.snapshot.target_datetime}
        return self.filter_kwargs
