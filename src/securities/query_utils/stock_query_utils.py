from itertools import chain
from operator import attrgetter
from typing import Iterable

from django.db.models import Sum

from actions.buys.models import Buy
from actions.capital_raise.models import CapitalRaise
from actions.models import ActionTypeChoice
from actions.option_settlements.models import OptionSettlement
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit
from actions.security_withdrawals.models import SecurityWithdrawal
from actions.stock_right_usages.models import StockRightUsage
from actions.underwrites.models import UnderwriteConversion
from securities.exceptions import InvalidActionTypeForTargetSecurity
from securities.models import Security
from securities.query_utils.base import BaseSecurityQueryUtils


class StockQueryUtils(BaseSecurityQueryUtils):
    @classmethod
    def get_related_actions_for_a_portfolio(
        cls,
        portfolio,
        securities_with_trade_market: Iterable[Security],
        target_datetime,
    ):
        stock_security_with_trade_market = securities_with_trade_market
        security_ids = [item.id for item in stock_security_with_trade_market]
        security_map = {item.id: item for item in stock_security_with_trade_market}
        actions_filter = {
            'security_id__in': security_ids,
            'datetime__lte': target_datetime,
            'portfolio': portfolio,
        }
        buy_data = (
            Buy.objects.filter(
                **actions_filter,
            )
            .values('datetime', 'security_id')
            .annotate(
                total_value=Sum('total_value'),
                volume=Sum('volume'),
            )
        )
        buys = []
        for item in buy_data:
            buys.append(
                Buy(
                    action_type=ActionTypeChoice.BUY,
                    datetime=item['datetime'],
                    total_value=item['total_value'],
                    volume=item['volume'],
                    portfolio=portfolio,
                    security=security_map[item['security_id']],
                )
            )

        sale_data = (
            Sale.objects.filter(**actions_filter)
            .values('datetime', 'security_id')
            .annotate(
                total_value=Sum('total_value'),
                volume=Sum('volume'),
            )
        )
        sales = []
        for item in sale_data:
            sales.append(
                Sale(
                    action_type=ActionTypeChoice.SALE,
                    datetime=item['datetime'],
                    total_value=item['total_value'],
                    volume=item['volume'],
                    portfolio=portfolio,
                    security=security_map[item['security_id']],
                )
            )

        security_deposit_queryset = SecurityDeposit.objects.filter(**actions_filter)
        security_withdrawal_queryset = SecurityWithdrawal.objects.filter(
            **actions_filter
        )

        capital_raise_queryset = CapitalRaise.objects.filter(**actions_filter)
        stock_right_usage_queryset = StockRightUsage.objects.filter(
            original_security_id__in=security_ids,
            datetime__lte=target_datetime,
            portfolio=portfolio,
        )
        option_settlement_queryset = OptionSettlement.objects.filter(
            underlying_asset_id__in=security_ids,
            datetime__lte=target_datetime,
            portfolio=portfolio,
        )
        underwrite_queryset = UnderwriteConversion.objects.filter(
            underlying_asset_id__in=security_ids,
            datetime__lte=target_datetime,
            portfolio=portfolio,
        )
        actions = sorted(
            chain(
                buys,
                sales,
                security_deposit_queryset,
                security_withdrawal_queryset,
                capital_raise_queryset,
                stock_right_usage_queryset,
                option_settlement_queryset,
                underwrite_queryset,
            ),
            key=attrgetter('datetime'),
        )
        for item in actions:
            attr = StockQueryUtils.get_security_attr_of_action(item)
            setattr(item, attr, security_map[getattr(item, f'{attr}_id')])
        return actions

    @classmethod
    def get_security_attr_of_action(cls, action):
        action_stock_variable_map = {
            ActionTypeChoice.BUY: 'security',
            ActionTypeChoice.SALE: 'security',
            ActionTypeChoice.SECURITY_DEPOSIT: 'security',
            ActionTypeChoice.SECURITY_WITHDRAWAL: 'security',
            ActionTypeChoice.CAPITAL_RAISE: 'security',
            ActionTypeChoice.STOCK_RIGHT_USAGE: 'original_security',
            ActionTypeChoice.OPTION_SETTLEMENT: 'underlying_asset',
            ActionTypeChoice.UNDERWRITE_CONVERSION: 'underlying_asset',
        }
        if action.action_type not in action_stock_variable_map:
            raise InvalidActionTypeForTargetSecurity
        return action_stock_variable_map[action.action_type]
