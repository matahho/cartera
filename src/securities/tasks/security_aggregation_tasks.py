from django.conf import settings
from django.db.models import Sum

from core.celery_config import app

from securities.tasks.security_performance_task import update_security_performance_task


@app.task(
    name='update_security_aggregation_task',
    routing_key=settings.SECURITY_AGGREGATION_ROUTING_KEY,
    soft_time_limit=5 * 60,
)
def update_security_aggregation_task(portfolio_id, security_id):
    from securities.models import SecurityChange, SecurityAggregation

    security_total_tradable_volume = (
        SecurityChange.objects.filter(
            portfolio=portfolio_id, is_tradable=True, security=security_id
        ).aggregate(Sum('volume_change'))['volume_change__sum']
        or 0
    )

    security_total_non_tradable_volume = (
        SecurityChange.objects.filter(
            portfolio=portfolio_id, is_tradable=False, security=security_id
        ).aggregate(Sum('volume_change'))['volume_change__sum']
        or 0
    )

    aggregation, _ = SecurityAggregation.objects.update_or_create(
        security_id=security_id,
        portfolio_id=portfolio_id,
        defaults={
            'total_non_tradable_volume': security_total_non_tradable_volume,
            'total_tradable_volume': security_total_tradable_volume,
        },
    )
    update_security_performance_task.delay(portfolio_id, security_id, aggregation.id)
