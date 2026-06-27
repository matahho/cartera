from collections import defaultdict

from commissions.cashbacks.models import Cashback
from core.singleton import SingletonMetaClass
from xtra.ttl_cache import ttl_cache


class CashbackRepository(metaclass=SingletonMetaClass):
    @ttl_cache(ttl_in_seconds=60 * 60)
    def _get_cashback_cache_map_by_portfolio_id(self, portfolio_id):
        portfolio_id = int(portfolio_id)
        cashbacks = Cashback.objects.filter(portfolio_id=portfolio_id)

        cashback_map = defaultdict(list)
        for cashback in cashbacks:
            cashback_map[cashback.broker_id].append(cashback)
        return cashback_map

    def get_by_portfolio_broker_and_date(self, portfolio, broker, date):
        cashback_map = self._get_cashback_cache_map_by_portfolio_id(portfolio.id)
        for cashback in cashback_map.get(broker.id, []):
            if cashback.start_date <= date <= cashback.end_date:
                return cashback
        return None
