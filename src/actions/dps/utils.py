import datetime
import logging

from django.conf import settings
from django.db import transaction

from actions.dps.models import DPS
from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from securities.models import SecurityChange, Security, SecurityAggregation

logger = logging.getLogger('django')


def create_dps_for_respective_portfolios(
    dividend_data, portfolio_qs, tracing_number, actor
):
    is_valid = validate_dividend_data(dividend_data)
    if not is_valid:
        logger.warning(
            'Invalid Dividend object with tracing number: %s',
            str(dividend_data['tracing_number']),
            exc_info=True,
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
            portfolio__in=portfolio_qs,
        )
        .distinct('portfolio')
        .values_list('portfolio', flat=True)
    )
    counter = 0
    with transaction.atomic():
        for portfolio_id in portfolios_owning_the_security:
            if (
                SecurityAggregation.get_total_tradable_shares_count_for_a_datetime(
                    security,
                    {'datetime__lte': decision_datetime, 'portfolio_id': portfolio_id},
                )
                > 0
            ):
                DPS.objects.create_with_explicit_actor(
                    dividend_per_share=dividend_data['dps'],
                    portfolio_id=portfolio_id,
                    security=security,
                    datetime=decision_datetime,
                    actor=actor,
                    tracing_number=tracing_number,
                    payday=decision_datetime
                    + datetime.timedelta(days=DPS.DPS_DEFAULT_PAYDAY_IN_DAYS),
                )
                counter += 1
    logger.info(
        f"Register DPS with tracing number of {dividend_data['tracing_number']} to "
        f'{counter} portfolios'
    )


def validate_dividend_data(dividend_data):
    return not dividend_data['dps'] == 0
