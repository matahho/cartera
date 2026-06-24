from actions.capital_raise.models import CapitalRaise
from actions.denied_stock_right_usages.models import DeniedStockRightUsage
from actions.models import ActionTypeChoice
from actions.stock_right_dismissals.models import StockRightDismissal
from actions.stock_right_usages.models import StockRightUsage
from securities.query_utils.base import BaseSecurityQueryUtils
from securities.query_utils.common_actions_mixin import CommonActionsQueryUtilsMixin


class StockRightQueryUtils(BaseSecurityQueryUtils, CommonActionsQueryUtilsMixin):
    QUERY_METHODS_AND_SECURITY_FIELD_REGISTRY = {
        ActionTypeChoice.DEPOSIT: None,
        ActionTypeChoice.WITHDRAWAL: None,
        ActionTypeChoice.BUY: ('_get_buys', 'security'),
        ActionTypeChoice.SALE: ('_get_sales', 'security'),
        ActionTypeChoice.CAPITAL_RAISE: ('_get_capital_raises', 'stock_right_security'),
        ActionTypeChoice.PORTFOLIO_MANAGER_COMMISSION: None,
        ActionTypeChoice.FINANCIAL_COST: None,
        ActionTypeChoice.DPS: None,
        ActionTypeChoice.CHECKOUT_AND_DEPOSIT: None,
        ActionTypeChoice.CHECKOUT_AND_WITHDRAWAL: None,
        ActionTypeChoice.DENIED_STOCK_RIGHT_USAGE: (
            '_get_denied_stock_right_usages',
            'stock_right_security',
        ),
        ActionTypeChoice.STOCK_RIGHT_USAGE: (
            '_get_stock_right_usages',
            'stock_right_security',
        ),
        ActionTypeChoice.STOCK_RIGHT_DISMISSAL: (
            '_get_stock_right_dismissals',
            'stock_right_security',
        ),
        ActionTypeChoice.SECURITY_DEPOSIT: ('_get_security_deposits', 'security'),
        ActionTypeChoice.SECURITY_WITHDRAWAL: ('_get_security_withdrawals', 'security'),
        ActionTypeChoice.CAPITAL_RAISE_REGISTRATION: None,
        ActionTypeChoice.INVESTMENT_YIELD: None,
        ActionTypeChoice.OPTION_SETTLEMENT: None,
        ActionTypeChoice.UNDERWRITE_CONVERSION: None,
        ActionTypeChoice.INCOME: None,
        ActionTypeChoice.RECEIVABLE_TRANSFER: None,
        ActionTypeChoice.COST_AMENDMENT: ('_get_cost_amendments', 'security'),
    }

    @classmethod
    def _get_capital_raises(
        cls,
        portfolio,
        securities_with_trade_market,
        target_datetime,
        *args,
        **extra_filter_kwargs
    ):
        return list(
            CapitalRaise.objects.filter(
                stock_right_security__in=securities_with_trade_market,
                datetime__lte=target_datetime,
                portfolio=portfolio,
                **extra_filter_kwargs
            )
        )

    @classmethod
    def _get_stock_right_usages(
        cls,
        portfolio,
        securities_with_trade_market,
        target_datetime,
        *args,
        **extra_filter_kwargs
    ):
        return list(
            StockRightUsage.objects.filter(
                stock_right_security__in=securities_with_trade_market,
                datetime__lte=target_datetime,
                portfolio=portfolio,
                **extra_filter_kwargs
            )
        )

    @classmethod
    def _get_stock_right_dismissals(
        cls,
        portfolio,
        securities_with_trade_market,
        target_datetime,
        *args,
        **extra_filter_kwargs
    ):
        return list(
            StockRightDismissal.objects.filter(
                stock_right_security__in=securities_with_trade_market,
                datetime__lte=target_datetime,
                portfolio=portfolio,
                **extra_filter_kwargs
            )
        )

    @classmethod
    def _get_denied_stock_right_usages(
        cls,
        portfolio,
        securities_with_trade_market,
        target_datetime,
        *args,
        **extra_filter_kwargs
    ):
        return list(
            DeniedStockRightUsage.objects.filter(
                stock_right_security__in=securities_with_trade_market,
                datetime__lte=target_datetime,
                portfolio=portfolio,
                **extra_filter_kwargs
            )
        )
