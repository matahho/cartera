import pytest
from brokers.models.broker import BrokerOMSChoice
from brokers.default_broker import get_default_broker
from brokers.models import Broker
from brokers.repository import BrokerRepository


@pytest.fixture(autouse=True)
def clear_broker_repo():
    BrokerRepository.invalidate_instance()


@pytest.fixture(autouse=True)
def broker():
    return get_default_broker()


@pytest.fixture
def brokers():
    brokers = []
    for i in range(5):
        brokers.append(
            Broker.objects.create(
                name='Broker {}'.format(i + 10),
                uuid=f'55f1362a-4ab9-4121-9b6b-8c515fe7181{i}',
                csd_code=f'CSD Iran code - {i}',
                oms=BrokerOMSChoice.SAHRA,
            )
        )
    return brokers


@pytest.fixture
def broker_without_oms():
    return Broker.objects.create(
        name='Broker without OMS',
        uuid='0dffe1fd-0fb3-4ef8-b303-4100943fc4ba',
        csd_code='WITHOUT_OMS',
        oms=None,
    )
