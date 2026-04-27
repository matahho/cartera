from brokers.models import Broker
from core.singleton import SingletonMetaClass
from xtra.ttl_cache import ttl_cache


class BrokerRepository(metaclass=SingletonMetaClass):
    @ttl_cache(ttl_in_seconds=60 * 60)
    def get_broker_cache_map_by_id(self):
        return Broker.objects.all().in_bulk(field_name='id')

    @ttl_cache(ttl_in_seconds=60 * 60)
    def get_broker_cache_map_by_uuid(self):
        broker_map_by_id = self.get_broker_cache_map_by_id()
        return {broker.uuid: broker for broker in broker_map_by_id.values()}

    def get_by_id(self, broker_id):
        return self.get_broker_cache_map_by_id().get(broker_id)

    def get_by_uuid(self, broker_uuid):
        return self.get_broker_cache_map_by_uuid().get(broker_uuid)
