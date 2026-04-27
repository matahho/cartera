import logging
from uuid import UUID

from brokers.models import Broker
from brokers.models.broker import BrokerOMSChoice

logger = logging.getLogger('django')


def get_default_broker():
    DEFAULT_UUID = UUID('f5cab324-665c-49a7-b4a5-6ba823982251')

    default_broker, is_created = Broker.objects.get_or_create(
        uuid=DEFAULT_UUID,
        defaults={
            'name': 'Enigma Default Broker',
            'csd_code': 'DEFAULT_BROKER_CSD_IRAN_CODE',
            'oms': BrokerOMSChoice.SAHRA,
        },
    )
    if is_created:
        logger.warning('Default broker was created.')

    return default_broker
