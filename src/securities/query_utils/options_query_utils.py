from actions.models import ActionTypeChoice
from actions.option_settlements.models import OptionSettlement
from securities.query_utils.base import BaseSecurityQueryUtils
from securities.query_utils.common_actions_mixin import CommonActionsQueryUtilsMixin


class OptionQueryUtils(BaseSecurityQueryUtils, CommonActionsQueryUtilsMixin):
    QUERY_METHODS_AND_SECURITY_FIELD_REGISTRY = {
        ActionTypeChoice.DEPOSIT: None,
        ActionTypeChoice.WITHDRAWAL: None,
        ActionTypeChoice.BUY: ('_get_buys', 'security'),
        ActionTypeChoice.SALE: ('_get_sales', 'security'),
        ActionTypeChoice.CAPITAL_RAISE: None,
        ActionTypeChoice.PORTFOLIO_MANAGER_COMMISSION: None,
        ActionTypeChoice.FINANCIAL_COST: None,
        ActionTypeChoice.DPS: None,
        ActionTypeChoice.CHECKOUT_AND_DEPOSIT: None,
        ActionTypeChoice.CHECKOUT_AND_WITHDRAWAL: None,
        ActionTypeChoice.DENIED_STOCK_RIGHT_USAGE: None,
        ActionTypeChoice.STOCK_RIGHT_USAGE: None,
        ActionTypeChoice.STOCK_RIGHT_DISMISSAL: None,
        ActionTypeChoice.SECURITY_DEPOSIT: ('_get_security_deposits', 'security'),
        ActionTypeChoice.SECURITY_WITHDRAWAL: ('_get_security_withdrawals', 'security'),
        ActionTypeChoice.CAPITAL_RAISE_REGISTRATION: None,
        ActionTypeChoice.INVESTMENT_YIELD: None,
        ActionTypeChoice.OPTION_SETTLEMENT: ('_get_option_settlements', 'security'),
        ActionTypeChoice.UNDERWRITE_CONVERSION: None,
        ActionTypeChoice.INCOME: None,
        ActionTypeChoice.RECEIVABLE_TRANSFER: None,
        ActionTypeChoice.COST_AMENDMENT: ('_get_cost_amendments', 'security'),
    }

    @classmethod
    def _get_option_settlements(
        cls,
        portfolio,
        securities_with_trade_market,
        target_datetime,
        *args,
        **extra_filter_kwargs
    ):
        return list(
            OptionSettlement.objects.filter(
                re_portfolio=portfolio,
                security__in=securities_with_trade_market,
                datetime__lte=target_datetime,
                **extra_filter_kwargs
            )
        )
