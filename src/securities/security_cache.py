from core.singleton import SingletonMetaClass
from securities.models import SecurityWithTradeMarket
from xtra.ttl_cache import ttl_cache


class SecurityRepository(metaclass=SingletonMetaClass):
    @ttl_cache(ttl_in_seconds=60 * 10)
    def _get_security_cache(self):
        return list(
            SecurityWithTradeMarket.objects.all().select_related(
                'underwrite_detail', 'fund_detail', 'option_detail'
            )
        )

    @ttl_cache(ttl_in_seconds=60 * 10)
    def get_security_cache_map_by_id(self):
        return {security.id: security for security in self._get_security_cache()}

    @ttl_cache(ttl_in_seconds=60 * 10)
    def get_security_cache_map_by_enigma_id(self):
        return {security.enigma_id: security for security in self._get_security_cache()}

    def get_by_id(self, security_id):
        return self.get_security_cache_map_by_id().get(security_id)

    def get_by_enigma_id(self, enigma_id):
        return self.get_security_cache_map_by_enigma_id().get(enigma_id)

    def get_many_by_id(self, security_ids):
        sec_cache = self.get_security_cache_map_by_id()
        return [sec_cache[sec_id] for sec_id in security_ids]

    def get_many_by_enigma_id(self, enigma_ids):
        sec_cache = self.get_security_cache_map_by_enigma_id()
        return [sec_cache[enigma_id] for enigma_id in enigma_ids]
