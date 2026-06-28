import datetime
import logging

from django.conf import settings
from django.db import transaction
from django.db.models import Sum

from actions.capital_raise.exceptions import (
    CapitalRaiseWithInvalidRaiseAmountError,
    CapitalRaiseWithInvalidCapitalBeforeRaiseError,
    ZeroSumRaiseAmount,
    CapitalRaiseInvalidDataError,
)
from actions.capital_raise.models import CapitalRaise
from actions.capital_raise.models import CapitalRaiseRegistration
from actions.models import ActionTypeChoice
from actions.utils import get_default_time_of_action_type
from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from securities import utils as security_util
from securities.models import Security, SecurityChange
from securities.security_aggregation import SecurityAggregation

logger = logging.getLogger('django')


def validate_capital_raise_data(capital_raise_data):
    total_raise = sum(
        [
            int(capital_raise_data['outsiders_equity_amount']),
            int(capital_raise_data['outsiders_equity_with_stock_right_denial_amount']),
            int(capital_raise_data['accumulated_profit_amount']),
            int(capital_raise_data['retained_earnings_amount']),
            int(capital_raise_data['revaluation_amount']),
            int(capital_raise_data['share_premium_amount']),
        ]
    )
    if total_raise < 0:
        raise CapitalRaiseWithInvalidRaiseAmountError(
            f'Capital raise with invalid raise amount with license ID: {capital_raise_data['license_id']}'
        )
    if total_raise == 0:
        raise ZeroSumRaiseAmount(
            f'Capital raise with zero sum raise amount with license ID: {capital_raise_data['license_id']}'
        )
    if int(capital_raise_data['capital_before_raise']) <= 0:
        raise CapitalRaiseWithInvalidCapitalBeforeRaiseError(
            f'Capital raise with invalid capital before raise with license ID: {capital_raise_data['license_id']}'
        )


def create_capital_raise_for_respective_portfolios(
    capital_raise_data, portfolio_qs, tracing_number, actor
):
    is_zero_sum_raise = False
    try:
        validate_capital_raise_data(capital_raise_data)
    except ZeroSumRaiseAmount:
        is_zero_sum_raise = True
    except CapitalRaiseInvalidDataError as e:
        logger.exception(e)
        return

    security = Security.objects.get(enigma_id=capital_raise_data['security_id'])
    stock_right_security = Security.objects.filter(
        symbol=security.symbol + security_util.STOCK_RIGHT_SYMBOL_LAST_CHAR
    ).first()
    decision_date = datetime.datetime.strptime(
        capital_raise_data['decision_date'], settings.DATE_STR_FORMAT
    )
    decision_datetime = datetime.datetime.combine(
        decision_date, get_default_time_of_action_type(ActionTypeChoice.CAPITAL_RAISE)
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
        .values('portfolio_id')
        .order_by('portfolio_id')
        .annotate(total=Sum('volume_change'))
        .filter(total__gt=0)
        .values('portfolio_id', 'total')
    )
    portfolios_owning_the_security = {
        item['portfolio_id']: item['total'] for item in portfolios_owning_the_security
    }

    outsider_amount = float(
        capital_raise_data['outsiders_equity_amount']
        + capital_raise_data['outsiders_equity_with_stock_right_denial_amount']
    )

    with transaction.atomic():
        if bool(capital_raise_data['is_revised']):
            deleted = CapitalRaise.objects.filter(
                portfolio_id__in=portfolios_owning_the_security.keys(),
                datetime__date=decision_datetime.date(),
                security=security,
            ).delete()
            logger.info(
                f"Deleted Capital Raise for revised capital raise with tracing"
                f" number {capital_raise_data['tracing_number']}: {deleted} "
            )

        if is_zero_sum_raise:
            logger.info(
                f"Skip creating capital raise as it is zero sum with tracing number"
                f" {capital_raise_data['tracing_number']}"
            )
            return
        for portfolio_id, volume in portfolios_owning_the_security.items():
            CapitalRaise.objects.create_with_explicit_actor(
                actor=actor,
                capital_before_raise=capital_raise_data['capital_before_raise'],
                portfolio_id=portfolio_id,
                security=security,
                datetime=decision_datetime,
                tracing_number=tracing_number,
                outsiders_equity_amount=outsider_amount,
                accumulated_profit_amount=capital_raise_data[
                    'accumulated_profit_amount'
                ],
                retained_earnings_amount=capital_raise_data['retained_earnings_amount'],
                revaluation_amount=capital_raise_data['revaluation_amount'],
                share_premium_amount=capital_raise_data['share_premium_amount'],
                market_cap_before_raise=capital_raise_data['market_cap_before_raise'],
                stock_right_security=stock_right_security,
                owned_shares_count_before_raise=volume,
            )
    logger.info(
        f"Created capital raise with tracing number of {capital_raise_data['tracing_number']} to "
        f'{len(portfolios_owning_the_security)} portfolios'
    )


def create_capital_raise_registration_for_respective_portfolios(
    capital_raise_registration_data, portfolio_qs, tracing_number, actor
):
    security = Security.objects.get(
        enigma_id=capital_raise_registration_data['security_id']
    )
    registration_date = datetime.datetime.strptime(
        capital_raise_registration_data['registration_date'], settings.DATE_STR_FORMAT
    )
    registration_datetime = datetime.datetime.combine(
        registration_date,
        get_default_time_of_action_type(ActionTypeChoice.CAPITAL_RAISE_REGISTRATION),
    )

    portfolios_owning_non_tradable_security = {
        portfolio: SecurityAggregation.get_total_non_tradable_shares_count_for_a_datetime(
            security,
            {
                'portfolio': portfolio,
                'datetime__lt': registration_datetime,
            },
        )
        for portfolio in portfolio_qs
    }

    portfolios_owning_non_tradable_security = {
        portfolio: volume
        for portfolio, volume in portfolios_owning_non_tradable_security.items()
        if volume > 0
    }
    with transaction.atomic():
        if bool(capital_raise_registration_data['is_revised']):
            CapitalRaiseRegistration.objects.filter(
                datetime__date=registration_date,
                security=security,
                portfolio__in=portfolios_owning_non_tradable_security.keys(),
            ).delete()
        for portfolio, volume in portfolios_owning_non_tradable_security.items():
            CapitalRaiseRegistration.objects.create_with_explicit_actor(
                actor=actor,
                tracing_number=tracing_number,
                security=security,
                portfolio=portfolio,
                datetime=registration_datetime,
                registered_bonus_shares_count=volume,
            )
    logger.info(
        f'Registered {len(portfolios_owning_non_tradable_security)} capital raises with tracing number of '
        f"{capital_raise_registration_data['license_id']} "
    )
