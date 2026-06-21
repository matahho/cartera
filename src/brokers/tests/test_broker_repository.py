import pytest

from brokers.models import Broker
from brokers.repository import BrokerRepository


class TestBrokerRepository:
    @pytest.mark.django_db()
    def test_brokerNameContainsHalfSpace_getBrokerCacheMapByName_normalizedNameKeyExists(
        self,
    ):
        broker = Broker.objects.create(
            name='Broker\u200c10',
            csd_code='CSD-HALF-SPACE-BROKER',
        )

        broker_by_name = BrokerRepository().get_broker_cache_map_by_name()

        assert broker_by_name['Broker 10'] == broker
