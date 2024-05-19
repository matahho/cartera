import datetime
import json
import logging

from django.conf import settings
from django.db import transaction

from actions.capital_raise.models import CapitalRaise, CapitalRaiseRegistration
from actions.models import ActorChoice
from core.consumer import CarteraKafkaConsumer
from securities.models import Security

logger = logging.getLogger('django')


def consume_capital_raise_registrations():
    consumer = CarteraKafkaConsumer()
    consumer.subscribe([settings.KAFKA_CAPITAL_RAISE_REGISTRATION_TOPIC_NAME])

    while True:
        msg = consumer.poll(1.0)
        if msg is None:
            continue
        if msg.error():
            logger.error('Consumer error: {}'.format(msg.error()))
            continue

        try:
            logger.info(
                f'Received Capital Raise event with following data: {msg.value().decode("utf-8")}'
            )
            capital_raise_registration_data = json.loads(msg.value().decode('utf-8'))
            create_capital_raise_registration_for_respective_portfolios(
                capital_raise_registration_data
            )
        except Exception as e:
            logger.error(e)

    consumer.close()


def create_capital_raise_registration_for_respective_portfolios(
    capital_raise_registration_data,
):
    security = Security.objects.get(
        enigma_id=capital_raise_registration_data['security_id']
    )
    cr_action_tracing_number = capital_raise_registration_data['license_id']
    decision_date = datetime.datetime.strptime(
        capital_raise_registration_data['registration_date'], settings.DATE_STR_FORMAT
    )
    decision_datetime = datetime.datetime.combine(
        decision_date, datetime.time(12, 0, 0), datetime.timezone.utc
    )
    capital_raises = CapitalRaise.objects.filter(
        tracing_number=cr_action_tracing_number,
    )
    with transaction.atomic():
        for cp_raise in capital_raises:
            CapitalRaiseRegistration.objects.create_with_explicit_actor(
                actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
                tracing_number=cr_action_tracing_number,
                security=security,
                portfolio=cp_raise.portfolio,
                datetime=decision_datetime,
                registered_bonus_share_counts=cp_raise.get_issued_bonus_share_volume(),
            )
    logger.info(
        f'Registered {len(capital_raises)} capital raises with tracing number of '
        f"{capital_raise_registration_data['license_id']} "
    )
