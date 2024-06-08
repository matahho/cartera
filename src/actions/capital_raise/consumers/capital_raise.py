import datetime
import json
import logging

from django.conf import settings
from django.db import transaction

from actions.capital_raise.models import CapitalRaise
from actions.models import ActorChoice
from core.consumer import CarteraKafkaConsumer
from securities import utils as security_util
from securities.models import SecurityAggregation, Security

logger = logging.getLogger('django')


def consume_capital_raises():
    consumer = CarteraKafkaConsumer()
    consumer.subscribe([settings.KAFKA_CAPITAL_RAISE_TOPIC_NAME])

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
            capital_raise_data = json.loads(msg.value().decode('utf-8'))
            create_capital_raise_for_respective_portfolios(capital_raise_data)
        except Exception as e:
            logger.error(e)

    consumer.close()


def create_capital_raise_for_respective_portfolios(capital_raise_data):
    security = Security.objects.get(enigma_id=capital_raise_data['security_id'])
    stock_right_security = None
    security_aggregations = SecurityAggregation.objects.filter(
        total_tradable_volume__gt=0,
        security=security,
    )
    outsider_amount = float(
        capital_raise_data['outsiders_equity_amount']
        + capital_raise_data['outsiders_equity_with_stock_right_denial_amount']
    )
    decision_date = datetime.datetime.strptime(
        capital_raise_data['decision_date'], settings.DATE_STR_FORMAT
    )
    decision_datetime = datetime.datetime.combine(
        decision_date, datetime.time(12, 0, 0), datetime.timezone.utc
    )

    if outsider_amount > 0:
        stock_right_security = Security.objects.filter(
            symbol=security.symbol + security_util.STOCK_RIGHT_SYMBOL_LAST_CHAR
        ).first()
    with transaction.atomic():
        for sec_aggregation in security_aggregations:
            CapitalRaise.objects.create_with_explicit_actor(
                actor=ActorChoice.ENIGMA_EVENT_PUBLISHER,
                capital_before_raise=capital_raise_data['capital_before_raise'],
                portfolio=sec_aggregation.portfolio,
                security=sec_aggregation.security,
                owned_share_count_before_raise=sec_aggregation.total_tradable_volume,
                datetime=decision_datetime,
                tracing_number=capital_raise_data['license_id'],
                outsiders_equity_amount=outsider_amount,
                accumulated_profit_amount=capital_raise_data[
                    'accumulated_profit_amount'
                ],
                retained_earnings_amount=capital_raise_data['retained_earnings_amount'],
                revaluation_amount=capital_raise_data['revaluation_amount'],
                share_premium_amount=capital_raise_data['share_premium_amount'],
                market_cap_before_raise=capital_raise_data['market_cap_before_raise'],
                stock_right_security=stock_right_security,
            )
    logger.info(
        f"Created capital raise with tracing number of {capital_raise_data['tracing_number']} to "
        f'{len(security_aggregations)} portfolios'
    )
