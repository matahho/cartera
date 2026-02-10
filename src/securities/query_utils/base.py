from typing import Iterable

from securities.models import SecurityWithTradeMarket


class BaseSecurityQueryUtils:
    @classmethod
    def get_related_actions_for_a_portfolio(
        cls,
        portfolio,
        securities_with_trade_market: Iterable[SecurityWithTradeMarket],
        target_datetime,
    ):
        raise NotImplementedError

    @classmethod
    def get_security_attr_of_action(cls, action):
        raise NotImplementedError

    @classmethod
    def get_related_security_of_action(cls, action):
        attr = cls.get_security_attr_of_action(action)
        return getattr(action, attr)
