import datetime
import json
import logging
from django.conf import settings
from django.db import transaction
from django.db.models import Sum
from actions.dps.models import DPS
from actions.models import ActorChoice
from core.consumer import CarteraKafkaConsumer
from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from portfolios.models import Portfolio
from securities.models import SecurityChange, Security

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
            create_dps_for_respective_portfolios(
                dividend_data=dividend_data,
                portfolio_qs=Portfolio.objects.all(),
                tracing_number=dividend_data['tracing_number'],
                actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
            )
        except Exception as e:
            logger.error(e)

    consumer.close()


def create_dps_for_respective_portfolios(
    dividend_data, portfolio_qs, tracing_number, actor
):
    is_valid = validate_dividend_data(dividend_data)
    if not is_valid:
        logger.error(
            f"Invalid Dividend object with tracing number: {dividend_data['tracing_number']}"
        )
        return
    security = Security.objects.get(enigma_id=dividend_data['security_id'])
    decision_date = datetime.datetime.strptime(
        dividend_data['decision_date'], settings.DATE_STR_FORMAT
    )

    decision_datetime = datetime.datetime.combine(
        decision_date, datetime.time(12, 0, 0), datetime.timezone.utc
    )
    end_datetime = get_timezone_adjusted_max_datetime_of_a_date(
        decision_date.strftime(settings.DATE_STR_FORMAT)
    )
    portfolios_owning_the_security = list(
        SecurityChange.objects.filter(
            datetime__lte=end_datetime,
            security=security,
            is_tradable=True,
            portfolio__in=portfolio_qs,
        )
        .values('portfolio_id')
        .order_by('portfolio_id')
        .annotate(total=Sum('volume_change'))
        .filter(total__gt=0)
        .values('portfolio_id', 'total')
    )
    with transaction.atomic():
        for portfolio_data in portfolios_owning_the_security:
            DPS.objects.create_with_explicit_actor(
                dividend_per_share=dividend_data['dps'],
                portfolio_id=portfolio_data['portfolio_id'],
                security=security,
                share_count=portfolio_data['total'],
                datetime=decision_datetime,
                actor=actor,
                tracing_number=tracing_number,
                payday=decision_datetime
                + datetime.timedelta(days=DPS.DPS_DEFAULT_PAYDAY_IN_DAYS),
            )
    logger.info(
        f"Register DPS with tracing number of {dividend_data['tracing_number']} to "
        f'{len(portfolios_owning_the_security)} portfolios'
    )


def validate_dividend_data(dividend_data):
    return not dividend_data['dps'] == 0
