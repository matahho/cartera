from operator import attrgetter
from typing import Iterable

from securities.exceptions import InvalidActionTypeForTargetSecurity
from securities.models import SecurityWithTradeMarket


class BaseSecurityQueryUtils:
    QUERY_METHODS_AND_SECURITY_FIELD_REGISTRY = None

    @classmethod
    def get_related_actions_for_a_portfolio(
        cls,
        portfolio,
        securities_with_trade_market: Iterable[SecurityWithTradeMarket],
        target_datetime,
        aggregate_trades=True,
        **extra_filter_kwargs,
    ):
        security_map = {item.id: item for item in securities_with_trade_market}
        actions = []
        for (
            action_type,
            query_set_field_name_tuple,
        ) in cls.QUERY_METHODS_AND_SECURITY_FIELD_REGISTRY.items():
            if query_set_field_name_tuple is not None:
                method_name = query_set_field_name_tuple[0]
                method = getattr(cls, method_name)
                actions.extend(
                    method(
                        portfolio,
                        securities_with_trade_market,
                        target_datetime,
                        aggregate_trades,
                        **extra_filter_kwargs,
                    )
                )
        actions = sorted(
            actions,
            key=attrgetter('datetime'),
        )
        for item in actions:
            attr = cls.get_security_attr_of_action(item)
            setattr(item, attr, security_map[getattr(item, f'{attr}_id')])
        return actions

    @classmethod
    def get_security_attr_of_action(cls, action):
        method_and_field_tuple = cls.QUERY_METHODS_AND_SECURITY_FIELD_REGISTRY[
            action.action_type
        ]
        if method_and_field_tuple is None:
            raise InvalidActionTypeForTargetSecurity
        return method_and_field_tuple[1]

    @classmethod
    def get_related_security_of_action(cls, action):
        attr = cls.get_security_attr_of_action(action)
        return getattr(action, attr)
