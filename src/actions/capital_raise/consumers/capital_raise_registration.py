import json
import logging

from confluent_kafka import KafkaException
from django.conf import settings

from actions.capital_raise.utils import (
    create_capital_raise_registration_for_respective_portfolios,
)
from actions.models import ActorChoice
from core.consumer import CarteraKafkaConsumer
from portfolios.models import Portfolio
from urllib.error import URLError

logger = logging.getLogger('django')


def consume_capital_raise_registrations():
    try:
        consumer = CarteraKafkaConsumer()
        consumer.subscribe([settings.KAFKA_CAPITAL_RAISE_REGISTRATION_TOPIC_NAME])
    except (KafkaException, TimeoutError, URLError) as e:
        logger.error(
            f'Kafka connection failed while consuming capital raise registration: {e}'
        )
        return
    logger.info('Consuming capital raise registrations')
    while True:
        msg = consumer.poll(1.0)
        if msg is None:
            continue
        if msg.error():
            logger.error('Consumer error: {}'.format(msg.error()))
            continue

        try:
            logger.info(
                f'Received Capital Raise event with following data: {msg.value().decode('utf-8')}'
            )
            capital_raise_registration_data = json.loads(msg.value().decode('utf-8'))
            create_capital_raise_registration_for_respective_portfolios(
                capital_raise_registration_data=capital_raise_registration_data,
                portfolio_qs=Portfolio.objects.all(),
                tracing_number=capital_raise_registration_data['license_id'],
                actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
            )
        except Exception as e:
            logger.error(e)
