import datetime
import json
import logging
from django.conf import settings
from django.db import transaction
from django.db.models import Sum
from actions.capital_raise.models import CapitalRaiseRegistration
from actions.models import ActorChoice
from core.consumer import CarteraKafkaConsumer
from portfolios.models import Portfolio
from securities.models import Security, SecurityChange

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
                capital_raise_registration_data=capital_raise_registration_data,
                portfolio_qs=Portfolio.objects.all(),
                tracing_number=capital_raise_registration_data['license_id'],
                actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
            )
        except Exception as e:
            logger.error(e)

    consumer.close()


def create_capital_raise_registration_for_respective_portfolios(
    capital_raise_registration_data, portfolio_qs, tracing_number, actor
):
    security = Security.objects.get(
        enigma_id=capital_raise_registration_data['security_id']
    )
    decision_date = datetime.datetime.strptime(
        capital_raise_registration_data['registration_date'], settings.DATE_STR_FORMAT
    )
    decision_datetime = datetime.datetime.combine(
        decision_date, datetime.time(12, 0, 0), datetime.timezone.utc
    )
    non_tradable_security_changes = (
        SecurityChange.objects.filter(
            security=security,
            is_tradable=False,
            datetime__lte=decision_datetime,
            portfolio__in=portfolio_qs,
        )
        .values('portfolio')
        .order_by('portfolio_id')
        .annotate(issued_bonus_share_volume=Sum('volume_change'))
    )
    with transaction.atomic():
        for sec_change in non_tradable_security_changes:
            portfolio = Portfolio.objects.get(id=sec_change.get('portfolio'))
            CapitalRaiseRegistration.objects.create_with_explicit_actor(
                actor=actor,
                tracing_number=tracing_number,
                security=security,
                portfolio=portfolio,
                datetime=decision_datetime,
                registered_bonus_share_counts=sec_change.get(
                    'issued_bonus_share_volume'
                ),
            )
    logger.info(
        f'Registered {len(non_tradable_security_changes)} capital raises with tracing number of '
        f"{capital_raise_registration_data['license_id']} "
    )
