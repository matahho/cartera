import datetime
import logging
from django.conf import settings
from django.db import transaction
from django.db.models import Sum
from actions.dps.models import DPS
from actions.utils import get_default_time_of_action_type
from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from securities.models import SecurityChange, Security
from actions.models import ActionTypeChoice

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
        decision_date,
        get_default_time_of_action_type(ActionTypeChoice.DPS),
    )
    end_datetime = get_timezone_adjusted_max_datetime_of_a_date(
        decision_date.strftime(settings.DATE_STR_FORMAT)
    )
    portfolios_owning_the_security = list(
        SecurityChange.objects.filter(
            datetime__lte=end_datetime,
            security=security,
            portfolio__in=portfolio_qs,
            is_tradable=True,
        )
        .values('portfolio_id')
        .order_by('portfolio_id')
        .annotate(total=Sum('volume_change'))
        .filter(total__gt=0)
        .values('portfolio_id', 'total')
    )
    portfolios_owning_the_security = {
        item['portfolio_id']: item['total'] for item in portfolios_owning_the_security
    }
    counter = 0
    with transaction.atomic():
        if bool(dividend_data['is_revised']):
            DPS.objects.filter(
                datetime__date=decision_date,
                security=security,
                portfolio_id__in=portfolios_owning_the_security.keys(),
            ).delete()

        for portfolio_id, volume in portfolios_owning_the_security.items():
            DPS.objects.create_with_explicit_actor(
                dividend_per_share=dividend_data['dps'],
                portfolio_id=portfolio_id,
                security=security,
                datetime=decision_datetime,
                actor=actor,
                tracing_number=tracing_number,
                payday=decision_datetime
                + datetime.timedelta(days=DPS.DPS_DEFAULT_PAYDAY_IN_DAYS),
                share_count=volume,
            )
            counter += 1
    logger.info(
        f"Register DPS with tracing number of {dividend_data['tracing_number']} to "
        f'{counter} portfolios'
    )


def validate_dividend_data(dividend_data):
    return not dividend_data['dps'] == 0
