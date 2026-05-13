import json
import logging

from confluent_kafka import KafkaException
from django.conf import settings

from actions.dps.utils import create_dps_for_respective_portfolios
from actions.models import ActorChoice
from core.consumer import CarteraKafkaConsumer
from portfolios.models import Portfolio
from urllib.error import URLError

logger = logging.getLogger('django')


def consume_dividends():
    try:
        consumer = CarteraKafkaConsumer()
        consumer.subscribe([settings.KAFKA_DPS_TOPIC_NAME])
    except (KafkaException, TimeoutError, URLError) as e:
        logger.error(f'Kafka connection failed while consuming DPS: {e}')
        return
    logger.info('Consuming DPS')
    while True:
        msg = consumer.poll(1.0)
        if msg is None:
            continue
        if msg.error():
            logger.error('Consumer error: {}'.format(msg.error()))
            continue

        try:
            logger.info(
                f'Received DPS event with following data: {msg.value().decode('utf-8')}'
            )
            dividend_data = json.loads(msg.value().decode('utf-8'))
            create_dps_for_respective_portfolios(
                dividend_data=dividend_data,
                portfolio_qs=Portfolio.objects.all(),
                tracing_number=dividend_data['tracing_number'],
                actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
            )
        except Exception as e:
            logger.error(e)
