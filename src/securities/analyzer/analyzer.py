from actions.capital_raise.models import CapitalRaise
from actions.models import ActionTypeChoice
from actions.sales.models import Sale
from securities import price
from securities.analyzer.strategies.option_strategy import OptionStrategy
from securities.analyzer.strategies.security_strategy import SecurityStrategy
from securities.analyzer.strategies.stock_right_strategy import StockRightStrategy
from securities.models import Security, SecurityChange
from securities.models.security import SecurityTypeChoices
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
        base_actions_qs = base_actions_qs and list(base_actions_qs)
        self.security_performance_strategy = self._get_strategy_class(security)(
            filter_kwargs=filter_kwargs,
            target_datetime=target_datetime,
            security=security,
            actions=base_actions_qs,
        )
        self.target_datetime = target_datetime
        self.security = security
        self.filter_kwargs = filter_kwargs
        self.security_changes = security_changes or SecurityChange.objects.filter(
            security=self.security,
            datetime__lte=self.target_datetime,
            **self.filter_kwargs
        ).prefetch_related('action', 'action__sale').order_by('datetime')
        self.cost = None
        self.sold_value = None
        self.sold_volume = None
        self.volume = None
        (
            self.sold_value_since_start,
            self.sold_volume_since_start,
        ) = (
            None,
            None,
        )

    def calculate_all(self):
        (
            self.sold_value_since_start,
            self.sold_volume_since_start,
        ) = self._calculate_sold_value_and_volume_since_start()
        last_opened_position_datetime = (
            self._get_last_opened_position_on_security_datetime()
        )
        actions = self.security_performance_strategy.get_queryset(
            last_opened_position_datetime=last_opened_position_datetime
        )
        security_performance_visitor = (
            self.security_performance_strategy.get_performance_visitor()
        )

        for action in actions:
            action.accept(security_performance_visitor)

        self.cost = security_performance_visitor.cost
        self.sold_volume = security_performance_visitor.sold_volume
        self.sold_value = security_performance_visitor.sold_value
        self.volume = security_performance_visitor.volume

    def _get_last_opened_position_on_security_datetime(self):
        if self.security.security_type == SecurityTypeChoices.STOCK_RIGHT:
            return self._get_stock_right_last_opened_position_on_security_datetime()

        last_buy_security_changes = list()
        volume_change = 0
        capital_raises = CapitalRaise.objects.filter(
            security=self.security,
            datetime__lte=self.target_datetime,
            **self.filter_kwargs
        ).select_related('security')
        security_changes = list(
            sorted([*self.security_changes, *capital_raises], key=lambda x: x.datetime)
        )
        for security_change in security_changes:
            if (
                security_change.security_id != self.security.id
                or security_change.datetime > self.target_datetime
            ):
                continue
            if isinstance(security_change, CapitalRaise):
                volume_change *= 1 + security_change.get_internal_capital_raise_rate()
                volume_change = int(volume_change)
            else:
                volume_change += security_change.volume_change
                volume_change = int(volume_change)
                last_buy_security_changes.append(security_change)
            if volume_change == 0:
                last_buy_security_changes.clear()

        if not last_buy_security_changes:
            return

        return last_buy_security_changes[0].datetime

    def _get_stock_right_last_opened_position_on_security_datetime(self):
        last_buy_security_changes = list()
        volume_change = 0
        original_security = get_original_security_of_a_stock_right(
            security=self.security
        )
        capital_raises = CapitalRaise.objects.filter(
            security=original_security,
            datetime__lte=self.target_datetime,
            **self.filter_kwargs
        )
        security_changes = list(
            sorted([*self.security_changes, *capital_raises], key=lambda x: x.datetime)
        )
        for security_change in security_changes:
            if security_change.datetime > self.target_datetime:
                continue
            if isinstance(security_change, CapitalRaise):
                volume_change *= 1 + security_change.get_external_capital_raise_rate()
                volume_change = int(volume_change)
                last_buy_security_changes.append(security_change)
            else:
                if security_change.security_id != self.security.id:
                    continue
                volume_change += security_change.volume_change
                last_buy_security_changes.append(security_change)
            if volume_change == 0:
                last_buy_security_changes.clear()

        if not last_buy_security_changes:
            return

        return last_buy_security_changes[0].datetime

    @property
    def value(self):
        return self.volume * (
            price.get_price_of_security_for_a_date(
                self.security.enigma_id, self.target_datetime.date()
            )
            or Security.SECURITY_NOMINAL_PRICE
        )

    def _get_strategy_class(self, security):
        return self.STRATEGY_MAP.get(security.security_type, SecurityStrategy)

    def _calculate_sold_value_and_volume_since_start(self):
        sold_value = 0
        sold_volume = 0
        for security_change in self.security_changes:
            if security_change.action.action_type == ActionTypeChoice.SALE:
                sale: Sale = security_change.action.get_subclass_related_instance()
                sold_value += sale.total_value
                sold_volume += sale.volume
        return sold_value, sold_volume
