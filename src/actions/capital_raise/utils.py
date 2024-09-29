import datetime
import logging

from django.conf import settings
from django.db import transaction
from django.db.models import Sum

from actions.capital_raise.models import CapitalRaise
from actions.capital_raise.models import CapitalRaiseRegistration
from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from portfolios.models import Portfolio
from securities import utils as security_util
from securities.models import Security, SecurityChange

logger = logging.getLogger('django')


def create_capital_raise_for_respective_portfolios(
    capital_raise_data, portfolio_qs, tracing_number, actor
):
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
        .filter(total__gt=0)
        .values('portfolio_id', 'total')
    )
    outsider_amount = float(
        capital_raise_data['outsiders_equity_amount']
        + capital_raise_data['outsiders_equity_with_stock_right_denial_amount']
    )

    if outsider_amount > 0:
        stock_right_security = Security.objects.filter(
            symbol=security.symbol + security_util.STOCK_RIGHT_SYMBOL_LAST_CHAR
        ).first()
    with transaction.atomic():
        for portfolio_data in portfolios_owning_the_security:
            CapitalRaise.objects.create_with_explicit_actor(
                actor=actor,
                capital_before_raise=capital_raise_data['capital_before_raise'],
                portfolio_id=portfolio_data['portfolio_id'],
                security=security,
                owned_share_count_before_raise=portfolio_data['total'],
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
