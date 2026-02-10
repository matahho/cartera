from itertools import chain
from operator import attrgetter

from django.db.models import Sum

from actions.buys.models import Buy
from actions.capital_raise.models import CapitalRaise
from actions.denied_stock_right_usages.models import DeniedStockRightUsage
from actions.models import ActionTypeChoice
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit
from actions.security_withdrawals.models import SecurityWithdrawal
from actions.stock_right_dismissals.models import StockRightDismissal
from actions.stock_right_usages.models import StockRightUsage
from securities.exceptions import InvalidActionTypeForTargetSecurity
from securities.query_utils.base import BaseSecurityQueryUtils


class StockRightQueryUtils(BaseSecurityQueryUtils):
    @classmethod
    def get_related_actions_for_a_portfolio(
        cls,
        portfolio,
        securities_with_trade_market,
        target_datetime,
    ):
        stock_right_security_with_trade_market = securities_with_trade_market
        security_ids = [item.id for item in stock_right_security_with_trade_market]
        security_map = {
            item.id: item for item in stock_right_security_with_trade_market
        }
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

        capital_raise_queryset = CapitalRaise.objects.filter(
            stock_right_security_id__in=security_ids,
            datetime__lte=target_datetime,
            portfolio=portfolio,
        )
        stock_right_usage_queryset = StockRightUsage.objects.filter(
            stock_right_security_id__in=security_ids,
            datetime__lte=target_datetime,
            portfolio=portfolio,
        )
        stock_right_dismissals_queryset = StockRightDismissal.objects.filter(
            stock_right_security_id__in=security_ids,
            datetime__lte=target_datetime,
            portfolio=portfolio,
        )
        denied_stock_right_usages_queryset = DeniedStockRightUsage.objects.filter(
            stock_right_security_id__in=security_ids,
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
                stock_right_dismissals_queryset,
                denied_stock_right_usages_queryset,
            ),
            key=attrgetter('datetime'),
        )
        for item in actions:
            attr = StockRightQueryUtils.get_security_attr_of_action(item)
            setattr(item, attr, security_map[getattr(item, f'{attr}_id')])
        return actions

    @classmethod
    def get_security_attr_of_action(cls, action):
        action_stock_right_variable_map = {
            ActionTypeChoice.BUY: 'security',
            ActionTypeChoice.SALE: 'security',
            ActionTypeChoice.SECURITY_DEPOSIT: 'security',
            ActionTypeChoice.SECURITY_WITHDRAWAL: 'security',
            ActionTypeChoice.CAPITAL_RAISE: 'stock_right_security',
            ActionTypeChoice.STOCK_RIGHT_USAGE: 'stock_right_security',
            ActionTypeChoice.STOCK_RIGHT_DISMISSAL: 'stock_right_security',
            ActionTypeChoice.DENIED_STOCK_RIGHT_USAGE: 'stock_right_security',
        }
        if action.action_type not in action_stock_right_variable_map:
            raise InvalidActionTypeForTargetSecurity
        return action_stock_right_variable_map[action.action_type]
