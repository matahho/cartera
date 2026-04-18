import pytest

from brokers.default_broker import get_default_broker
from brokers.models import Broker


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
            )
        )
    return brokers
