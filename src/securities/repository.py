from core.singleton import SingletonMetaClass
from securities.models import SecurityWithTradeMarket, SecurityMarketChangeLog
from xtra.ttl_cache import ttl_cache


class SecurityRepository(metaclass=SingletonMetaClass):
    @ttl_cache(ttl_in_seconds=60 * 60, max_size=1)
    def get_security_cache_map_by_id(self):
        security_map = (
            SecurityWithTradeMarket.objects.all()
            .select_related('underwrite_detail', 'fund_detail', 'option_detail')
            .in_bulk(field_name='id')
        )

        markets = SecurityMarketChangeLog.objects.all().order_by('security_id', '-date')
        for market in markets:
            sec = security_map[market.security_id]
            if hasattr(sec, 'trade_markets'):
                sec.trade_markets.append(market)
            else:
                sec.trade_markets = [market]
        return security_map

    @ttl_cache(ttl_in_seconds=60 * 60, max_size=1)
    def get_security_cache_map_by_enigma_id(self):
        sec_map_by_id = self.get_security_cache_map_by_id()
        return {security.enigma_id: security for security in sec_map_by_id.values()}

    @ttl_cache(ttl_in_seconds=60 * 60, max_size=1)
    def get_security_cache_map_by_name(self):
        security_map_by_id = self.get_security_cache_map_by_id()
        return {security.name: security for security in security_map_by_id.values()}

    def get_by_name(self, security_name):
        return self.get_security_cache_map_by_name().get(security_name)

    def get_by_id(self, security_id):
        security_id = int(security_id)
        return self.get_security_cache_map_by_id().get(security_id)

    def get_by_enigma_id(self, enigma_id):
        return self.get_security_cache_map_by_enigma_id().get(enigma_id)

    def get_many_by_id(self, security_ids):
        sec_cache = self.get_security_cache_map_by_id()
        return [sec_cache[int(sec_id)] for sec_id in security_ids]

    def get_many_by_enigma_id(self, enigma_ids):
        sec_cache = self.get_security_cache_map_by_enigma_id()
        return [sec_cache[enigma_id] for enigma_id in enigma_ids]
