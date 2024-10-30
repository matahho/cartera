import datetime
import logging

from django.conf import settings
from django.db import transaction
from django.db.models import Sum

from actions.capital_raise.exceptions import (
    CapitalRaiseWithInvalidRaiseAmountError,
    CapitalRaiseWithInvalidCapitalBeforeRaiseError,
    CapitalRaiseInvalidDataError,
)
from actions.capital_raise.models import CapitalRaise
from actions.capital_raise.models import CapitalRaiseRegistration
from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from securities import utils as security_util
from securities.models import Security, SecurityChange

logger = logging.getLogger('django')


def validate_capital_raise_data(capital_raise_data):
    if (
        sum(
            [
                int(capital_raise_data['outsiders_equity_amount']),
                int(
                    capital_raise_data[
                        'outsiders_equity_with_stock_right_denial_amount'
                    ]
                ),
                int(capital_raise_data['accumulated_profit_amount']),
                int(capital_raise_data['retained_earnings_amount']),
                int(capital_raise_data['revaluation_amount']),
                int(capital_raise_data['share_premium_amount']),
            ]
        )
        <= 0
    ):
        raise CapitalRaiseWithInvalidRaiseAmountError(
            f'Capital raise with invalid raise amount with license ID: {capital_raise_data["license_id"]}'
        )
    if int(capital_raise_data['capital_before_raise']) <= 0:
        raise CapitalRaiseWithInvalidCapitalBeforeRaiseError(
            f'Capital raise with invalid capital before raise with license ID: {capital_raise_data["license_id"]}'
        )


def create_capital_raise_for_respective_portfolios(
    capital_raise_data, portfolio_qs, tracing_number, actor
):
    try:
        validate_capital_raise_data(capital_raise_data)
    except CapitalRaiseInvalidDataError as e:
        logger.exception(e)
        return
    security = Security.objects.get(enigma_id=capital_raise_data['security_id'])
    stock_right_security = None
    decision_date = datetime.datetime.strptime(
        capital_raise_data['decision_date'], settings.DATE_STR_FORMAT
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
        .values('portfolio_id')
        .order_by('portfolio_id')
        .annotate(total=Sum('volume_change'))
        .values('portfolio_id', 'total')
    )
    portfolios_owning_the_security = {
        item['portfolio_id']: item['total'] for item in portfolios_owning_the_security
    }
    capital_raises = CapitalRaise.objects.filter(
        datetime__lte=end_datetime, security=security, portfolio__in=portfolio_qs
    )
    for item in capital_raises:
        portfolios_owning_the_security[item.portfolio.id] = (
            portfolios_owning_the_security.get(item.portfolio.id, 0)
            + item.get_dynamic_issued_bonus_share_volume()
        )

    portfolios_owning_the_security = {
        portfolio_id: volume
        for portfolio_id, volume in portfolios_owning_the_security.items()
        if volume > 0
    }

    outsider_amount = float(
        capital_raise_data['outsiders_equity_amount']
        + capital_raise_data['outsiders_equity_with_stock_right_denial_amount']
    )

    if outsider_amount > 0:
        stock_right_security = Security.objects.filter(
            symbol=security.symbol + security_util.STOCK_RIGHT_SYMBOL_LAST_CHAR
        ).first()
    with transaction.atomic():
        for portfolio_id in portfolios_owning_the_security:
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
        registration_date, datetime.time(12, 0, 0), datetime.timezone.utc
    )
    portfolios_owning_non_tradable_security = (
        SecurityChange.objects.filter(
            security=security,
            is_tradable=False,
            datetime__lte=registration_datetime,
            portfolio__in=portfolio_qs,
        )
        .values('portfolio')
        .order_by('portfolio_id')
        .annotate(total_non_tradable=Sum('volume_change'))
    )

    portfolios_owning_non_tradable_security = {
        item['portfolio']: item['total_non_tradable']
        for item in portfolios_owning_non_tradable_security
    }
    capital_raises = CapitalRaise.objects.filter(
        datetime__lte=registration_datetime,
        security=security,
        portfolio__in=portfolio_qs,
    )
    for item in capital_raises:
        portfolios_owning_non_tradable_security[item.portfolio.id] = (
            portfolios_owning_non_tradable_security.get(item.portfolio.id, 0)
            + item.get_dynamic_issued_bonus_share_volume()
        )

    portfolios_owning_non_tradable_security = {
        portfolio_id: volume
        for portfolio_id, volume in portfolios_owning_non_tradable_security.items()
        if volume > 0
    }
    with transaction.atomic():
        for portfolio_id in portfolios_owning_non_tradable_security:
            CapitalRaiseRegistration.objects.create_with_explicit_actor(
                actor=actor,
                tracing_number=tracing_number,
                security=security,
                portfolio_id=portfolio_id,
                datetime=registration_datetime,
            )
    logger.info(
        f'Registered {len(portfolios_owning_non_tradable_security)} capital raises with tracing number of '
        f"{capital_raise_registration_data['license_id']} "
    )
