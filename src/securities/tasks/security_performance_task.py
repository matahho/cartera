from itertools import chain
from operator import attrgetter

from django.conf import settings

from core.celery_config import app


@app.task(
    name='update_security_performance_task',
    routing_key=settings.SECURITY_PERFORMANCE_ROUTING_KEY,
    soft_time_limit=5 * 60,
)
def update_security_performance_task(portfolio_id, security_id, aggregation_id):
    from securities.models import SecurityPerformance
    from actions.buys.models import Buy
    from actions.sales.models import Sale
    from actions.capital_raise.models import CapitalRaise

    last_opened_position_datetime = get_last_opened_position_on_security_datetime(
        portfolio_id, security_id
    )
    buy_queryset = []
    sale_queryset = []
    capital_raise_queryset = []
    if last_opened_position_datetime:
        buy_queryset = Buy.objects.filter(
            datetime__gte=last_opened_position_datetime,
            portfolio=portfolio_id,
            security=security_id,
        )
        sale_queryset = Sale.objects.filter(
            datetime__gte=last_opened_position_datetime,
            portfolio=portfolio_id,
            security=security_id,
        )
        capital_raise_queryset = CapitalRaise.objects.filter(
            datetime__gte=last_opened_position_datetime,
            portfolio=portfolio_id,
            security=security_id,
        )

    actions = sorted(
        chain(buy_queryset, sale_queryset, capital_raise_queryset),
        key=attrgetter('datetime'),
    )

    security_performance, _ = SecurityPerformance.objects.update_or_create(
        security_aggregation_id=aggregation_id,
        defaults={
            'cost': 0,
            'sold_volume': 0,
            'sold_value': 0,
        },
    )

    cost, sold_volume, sold_value = calculate_performance_attrs_from_actions(
        actions, security_performance
    )

    security_performance.cost = cost
    security_performance.sold_volume = sold_volume
    security_performance.sold_value = sold_value

    security_performance.save()


def get_last_opened_position_on_security_datetime(portfolio_id, security_id):
    from securities.models import SecurityChange

    security_changes = (
        SecurityChange.objects.filter(portfolio=portfolio_id, security=security_id)
        .order_by('datetime')
        .select_related('action')
    )

    last_buy_security_changes = list()
    volume_change = 0
    for security_change in security_changes:
        volume_change += security_change.volume_change
        last_buy_security_changes.append(security_change)
        if volume_change == 0:
            last_buy_security_changes.clear()

    if not last_buy_security_changes:
        return

    return last_buy_security_changes[0].datetime


def calculate_performance_attrs_from_actions(actions, security_performance):
    volume = 0
    cost = 0
    sold_volume = 0
    sold_value = 0
    for action in actions:
        volume, cost, sold_volume, sold_value = security_performance.accept(
            action, volume, cost, sold_volume, sold_value
        )

    return cost, sold_volume, sold_value
