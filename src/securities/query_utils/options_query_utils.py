from itertools import chain
from operator import attrgetter
from typing import Iterable

from django.db.models import Sum

from actions.buys.models import Buy
from actions.models import ActionTypeChoice
from actions.option_settlements.models import OptionSettlement
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit
from actions.security_withdrawals.models import SecurityWithdrawal
from securities.exceptions import InvalidActionTypeForTargetSecurity
from securities.models import Security
from securities.query_utils.base import BaseSecurityQueryUtils


class OptionQueryUtils(BaseSecurityQueryUtils):
    @classmethod
    def get_related_actions_for_a_portfolio(
        cls,
        portfolio,
        securities_with_trade_market: Iterable[Security],
        target_datetime,
    ):
        option_security_with_trade_market = securities_with_trade_market
        security_ids = [item.id for item in option_security_with_trade_market]
        security_map = {item.id: item for item in option_security_with_trade_market}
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
        option_settlement_queryset = OptionSettlement.objects.filter(**actions_filter)
        actions = sorted(
            chain(
                buys,
                sales,
                security_deposit_queryset,
                security_withdrawal_queryset,
                option_settlement_queryset,
            ),
            key=attrgetter('datetime'),
        )
        for item in actions:
            attr = OptionQueryUtils.get_security_attr_of_action(item)
            setattr(item, attr, security_map[getattr(item, f'{attr}_id')])
        return actions

    @classmethod
    def get_security_attr_of_action(cls, action):
        action_option_variable_map = {
            ActionTypeChoice.BUY: 'security',
            ActionTypeChoice.SALE: 'security',
            ActionTypeChoice.SECURITY_DEPOSIT: 'security',
            ActionTypeChoice.SECURITY_WITHDRAWAL: 'security',
            ActionTypeChoice.OPTION_SETTLEMENT: 'security',
        }
        if action.action_type not in action_option_variable_map:
            raise InvalidActionTypeForTargetSecurity
        return action_option_variable_map[action.action_type]
