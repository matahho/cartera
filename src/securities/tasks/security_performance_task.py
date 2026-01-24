from django.conf import settings
from django.utils import timezone

from core.celery_config import app


@app.task(
    name='update_security_performance_task',
    routing_key=settings.SECURITY_PERFORMANCE_ROUTING_KEY,
    soft_time_limit=5 * 60,
)
def update_security_performance_task(portfolio_id, security_id, aggregation_id):
    from securities.models import SecurityPerformance
    from securities.analyzer.concrete_analyzers import PortfolioSecurityAnalyzer
    from securities.models import SecurityAggregation

    aggregation = SecurityAggregation.objects.get(id=aggregation_id)
    security_analyzer = PortfolioSecurityAnalyzer(
        target_datetime=timezone.now(),
        security=aggregation.security,
        portfolio=aggregation.portfolio,
        update_snapshot=True,
    )
    security_analyzer.calculate_all()
    security_performance, _ = SecurityPerformance.objects.update_or_create(
        security_aggregation_id=aggregation_id,
        defaults={
            'cost': security_analyzer.cost,
            'sold_volume': security_analyzer.sold_volume,
            'sold_value': security_analyzer.sold_value,
            'sold_volume_since_start': security_analyzer.sold_volume_since_start,
            'sold_value_since_start': security_analyzer.sold_value_since_start,
        },
    )
