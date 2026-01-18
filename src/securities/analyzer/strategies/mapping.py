from securities.analyzer.strategies.option_strategy import OptionStrategy
from securities.analyzer.strategies.security_strategy import StockStrategy
from securities.analyzer.strategies.stock_right_strategy import StockRightStrategy
from securities.models.security import SecurityTypeChoices


def get_performance_strategy_class(security):
    _SECURITY_PERFORMANCE_STRATEGY_MAP = {
        SecurityTypeChoices.STOCK_RIGHT: StockRightStrategy,
        SecurityTypeChoices.OPTION: OptionStrategy,
        SecurityTypeChoices.INSURER_OPTION: OptionStrategy,
        'default': StockStrategy,
    }
    return _SECURITY_PERFORMANCE_STRATEGY_MAP.get(security.security_type, StockStrategy)
