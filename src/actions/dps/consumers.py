import datetime
import json
import logging

from django.conf import settings
from django.db import transaction

from actions.dps.models import DPS
from actions.models import ActorChoice
from core.consumer import CarteraKafkaConsumer
from securities.models import SecurityAggregation

logger = logging.getLogger('django')


def consume_dividends():
    consumer = CarteraKafkaConsumer()
    consumer.subscribe([settings.KAFKA_DPS_TOPIC_NAME])

    while True:
        msg = consumer.poll(1.0)
        if msg is None:
            continue
        if msg.error():
            logger.error('Consumer error: {}'.format(msg.error()))
            continue

        try:
            logger.info(
                f'Received DPS event with following data: {msg.value().decode("utf-8")}'
            )
            dividend_data = json.loads(msg.value().decode('utf-8'))
            create_dps_for_respective_portfolios(dividend_data)
        except Exception as e:
            logger.error(e)

    consumer.close()


def create_dps_for_respective_portfolios(dividend_data):
    is_valid = validate_dividend_data(dividend_data)
    if not is_valid:
        logger.error(
            f"Invalid Dividend object with tracing number: {dividend_data['tracing_number']}"
        )
        return
    security_aggregations = SecurityAggregation.objects.filter(
        total_tradable_volume__gt=0,
        security__enigma_id=dividend_data['security_id'],
    )
    decision_date = datetime.datetime.strptime(
        dividend_data['decision_date'], settings.DATE_STR_FORMAT
    )
    decision_datetime = datetime.datetime.combine(
        decision_date, datetime.time(12, 0, 0), datetime.timezone.utc
    )
    with transaction.atomic():
        for sec_aggregation in security_aggregations:
            DPS.objects.create_with_explicit_actor(
                dividend_per_share=dividend_data['dps'],
                portfolio=sec_aggregation.portfolio,
                security=sec_aggregation.security,
                share_count=sec_aggregation.total_tradable_volume,
                datetime=decision_datetime,
                actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
                tracing_number=dividend_data['tracing_number'],
                payday=decision_datetime
                + datetime.timedelta(days=DPS.DPS_DEFAULT_PAYDAY_IN_DAYS),
            )
    logger.info(
        f"Register DPS with tracing number of {dividend_data['tracing_number']} to "
        f'{len(security_aggregations)} portfolios'
    )


def validate_dividend_data(dividend_data):
    return not dividend_data['dps'] == 0
