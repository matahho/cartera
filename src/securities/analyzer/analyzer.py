from securities import price
from securities.analyzer.strategies.option_strategy import OptionStrategy
from securities.analyzer.strategies.security_strategy import SecurityStrategy
from securities.analyzer.strategies.stock_right_strategy import StockRightStrategy
from securities.models import Security, SecurityChange
from securities.models.security import SecurityTypeChoices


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
        ).order_by('datetime')
        self.cost = None
        self.sold_value = None
        self.sold_volume = None
        self.volume = None

    def calculate_all(self):
        last_opened_position_datetime = (
            self.get_last_opened_position_on_security_datetime()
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

    def get_last_opened_position_on_security_datetime(self):
        last_buy_security_changes = list()
        volume_change = 0
        for security_change in self.security_changes:
            if (
                security_change.security_id != self.security.id
                or security_change.datetime > self.target_datetime
            ):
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
