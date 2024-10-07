from django.conf import settings

from core.celery_config import app
from securities.models import Security
from securities.tasks.security_performance_task import update_security_performance_task


@app.task(
    name='update_security_aggregation_task',
    routing_key=settings.SECURITY_AGGREGATION_ROUTING_KEY,
    soft_time_limit=5 * 60,
)
def update_security_aggregation_task(portfolio_id, security_id):
    from securities.models import SecurityAggregation
    from securities.models import SecurityChange

    security = Security.objects.get(id=security_id)
    security_total_volume = SecurityAggregation.get_total_shares_count_of_a_security(
        security, {'portfolio_id': portfolio_id}
    )

    security_total_non_tradable_volume = (
        SecurityAggregation.get_total_non_tradable_shares_count_for_a_datetime(
            security, {'portfolio_id': portfolio_id}
        )
    )

    if (
        security_total_volume == 0
        and not SecurityChange.objects.filter(
            portfolio_id=portfolio_id, security=security
        ).exists()
    ):
        SecurityAggregation.objects.filter(
            portfolio_id=portfolio_id,
            security_id=security_id,
        ).delete()
    else:
        aggregation, _ = SecurityAggregation.objects.update_or_create(
            security_id=security_id,
            portfolio_id=portfolio_id,
            defaults={
                'total_non_tradable_volume': security_total_non_tradable_volume,
                'total_tradable_volume': security_total_volume
                - security_total_non_tradable_volume,
            },
        )
        update_security_performance_task.delay(
            portfolio_id, security_id, aggregation.id
        )
