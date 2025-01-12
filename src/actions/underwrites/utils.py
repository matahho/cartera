from django.db import transaction
from django.db.models import Sum
from logging import getLogger
from actions.buys.models import Buy
from actions.exceptions import InvalidActionType
from actions.models import ActorChoice
from actions.underwrites.models import UnderwriteConversion
from core.utils.time import get_timezone_adjusted_min_datetime_of_a_date
from portfolios.models import Portfolio
from securities.models import SecurityChange
from securities.models.underwrite_details import UnderwriteDetails
from securities.utils import is_underwrite_security

logger = getLogger('django')


def create_underwrite_conversion_for_respective_portfolios(
    underwrite_detail: UnderwriteDetails,
    tracing_number,
    actor,
    portfolio_qs=Portfolio.objects.all(),
):
    underwrite_security = underwrite_detail.security

    portfolios_owning_the_security = list(
        SecurityChange.objects.filter(
            datetime__lte=underwrite_detail.conversion_date,
            security=underwrite_security,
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
            UnderwriteConversion.objects.create_with_explicit_actor(
                actor=actor,
                portfolio_id=portfolio_data['portfolio_id'],
                underwrite_security=underwrite_security,
                underlying_asset=underwrite_detail.underlying_asset,
                datetime=get_timezone_adjusted_min_datetime_of_a_date(
                    underwrite_detail.conversion_date
                ),
                volume=portfolio_data['total'],
                tracing_number=tracing_number,
            )
    logger.info(
        f'Created underwrite to {len(portfolios_owning_the_security)} portfolios'
    )


def reapply_underwrites_side_effect(buy: Buy):
    if not (isinstance(buy, Buy)):
        raise InvalidActionType

    security = buy.security
    portfolio = buy.portfolio

    if not is_underwrite_security(security=security):
        return
    underwrite_detail = UnderwriteDetails.objects.get(security=security)

    UnderwriteConversion.objects.filter(
        portfolio=portfolio, underwrite_security=security
    ).delete()

    create_underwrite_conversion_for_respective_portfolios(
        underwrite_detail=underwrite_detail,
        tracing_number=buy.uuid,
        actor=ActorChoice.ANOTHER_ACTION_SIDE_EFFECT,
        portfolio_qs=Portfolio.objects.filter(id=portfolio.id),
    )
