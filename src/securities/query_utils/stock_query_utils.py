from actions.capital_raise.models import CapitalRaise, CapitalRaiseRegistration
from actions.dps.models import DPS
from actions.investment_yields.models import InvestmentYield
from actions.models import ActionTypeChoice
from actions.option_settlements.models import OptionSettlement
from actions.stock_right_usages.models import StockRightUsage
from actions.underwrites.models import UnderwriteConversion
from securities.query_utils.base import BaseSecurityQueryUtils
from securities.query_utils.common_actions_mixin import CommonActionsQueryUtilsMixin


class StockQueryUtils(BaseSecurityQueryUtils, CommonActionsQueryUtilsMixin):
    QUERY_METHODS_AND_SECURITY_FIELD_REGISTRY = {
        ActionTypeChoice.DEPOSIT: None,
        ActionTypeChoice.WITHDRAWAL: None,
        ActionTypeChoice.BUY: ('_get_buys', 'security'),
        ActionTypeChoice.SALE: ('_get_sales', 'security'),
        ActionTypeChoice.CAPITAL_RAISE: ('_get_capital_raises', 'security'),
        ActionTypeChoice.PORTFOLIO_MANAGER_COMMISSION: None,
        ActionTypeChoice.FINANCIAL_COST: None,
        ActionTypeChoice.DPS: ('_get_dps', 'security'),
        ActionTypeChoice.CHECKOUT_AND_DEPOSIT: None,
        ActionTypeChoice.CHECKOUT_AND_WITHDRAWAL: None,
        ActionTypeChoice.DENIED_STOCK_RIGHT_USAGE: None,  # Fix
        ActionTypeChoice.STOCK_RIGHT_USAGE: (
            '_get_stock_right_usages',
            'original_security',
        ),
        ActionTypeChoice.STOCK_RIGHT_DISMISSAL: None,
        ActionTypeChoice.SECURITY_DEPOSIT: ('_get_security_deposits', 'security'),
        ActionTypeChoice.SECURITY_WITHDRAWAL: ('_get_security_withdrawals', 'security'),
        ActionTypeChoice.CAPITAL_RAISE_REGISTRATION: (
            '_get_capital_raise_registrations',
            'security',
        ),
        ActionTypeChoice.INVESTMENT_YIELD: ('_get_investment_yield', 'security'),
        ActionTypeChoice.OPTION_SETTLEMENT: (
            '_get_option_settlements',
            'underlying_asset',
        ),
        ActionTypeChoice.UNDERWRITE_CONVERSION: (
            '_get_underwrite_conversions',
            'underlying_asset',
        ),
        ActionTypeChoice.INCOME: None,
        ActionTypeChoice.RECEIVABLE_TRANSFER: None,  # Fix
        ActionTypeChoice.COST_AMENDMENT: ('_get_cost_amendments', 'security'),
    }

    @classmethod
    def _get_dps(
        cls,
        portfolio,
        securities_with_trade_market,
        target_datetime,
        *args,
        **extra_filter_kwargs
    ):
        return list(
            DPS.objects.filter(
                portfolio=portfolio,
                security__in=securities_with_trade_market,
                datetime__lte=target_datetime,
                **extra_filter_kwargs
            )
        )

    @classmethod
    def _get_investment_yield(
        cls,
        portfolio,
        securities_with_trade_market,
        target_datetime,
        *args,
        **extra_filter_kwargs
    ):
        return list(
            InvestmentYield.objects.filter(
                portfolio=portfolio,
                security__in=securities_with_trade_market,
                datetime__lte=target_datetime,
                **extra_filter_kwargs
            )
        )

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
                portfolio=portfolio,
                security__in=securities_with_trade_market,
                datetime__lte=target_datetime,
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
                original_security__in=securities_with_trade_market,
                datetime__lte=target_datetime,
                portfolio=portfolio,
                **extra_filter_kwargs
            )
        )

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
                underlying_asset__in=securities_with_trade_market,
                datetime__lte=target_datetime,
                portfolio=portfolio,
                **extra_filter_kwargs
            )
        )

    @classmethod
    def _get_underwrite_conversions(
        cls,
        portfolio,
        securities_with_trade_market,
        target_datetime,
        *args,
        **extra_filter_kwargs
    ):
        return list(
            UnderwriteConversion.objects.filter(
                underlying_asset__in=securities_with_trade_market,
                datetime__lte=target_datetime,
                portfolio=portfolio,
                **extra_filter_kwargs
            )
        )

    @classmethod
    def _get_capital_raise_registrations(
        cls,
        portfolio,
        securities_with_trade_market,
        target_datetime,
        *args,
        **extra_filter_kwargs
    ):
        return list(
            CapitalRaiseRegistration.objects.filter(
                portfolio=portfolio,
                security__in=securities_with_trade_market,
                datetime__lte=target_datetime,
                **extra_filter_kwargs
            )
        )
