from brokers.models import Broker
from core.singleton import SingletonMetaClass
from core.utils.persian import replace_half_space_with
from xtra.ttl_cache import ttl_cache


class BrokerRepository(metaclass=SingletonMetaClass):
    @ttl_cache(ttl_in_seconds=60 * 60, max_size=1)
    def get_broker_cache_map_by_id(self):
        return Broker.objects.all().in_bulk(field_name='id')

    @ttl_cache(ttl_in_seconds=60 * 60, max_size=1)
    def get_broker_cache_map_by_csd_id(self):
        return Broker.objects.all().in_bulk(field_name='csd_code')

    @ttl_cache(ttl_in_seconds=60 * 60, max_size=1)
    def get_broker_cache_map_by_name(self):
        return {
            replace_half_space_with(' ', broker.name): broker
            for broker in Broker.objects.all()
            if broker.name
        }

    def get_by_id(self, broker_id):
        broker_id = int(broker_id)
        return self.get_broker_cache_map_by_id().get(broker_id)

    def get_by_name(self, broker_name):
        if not broker_name:
            return None
        normalized_broker_name = replace_half_space_with(' ', broker_name)
        return self.get_broker_cache_map_by_name().get(normalized_broker_name)

    def get_by_csd_code(self, csd_code):
        return self.get_broker_cache_map_by_csd_id().get(csd_code)
