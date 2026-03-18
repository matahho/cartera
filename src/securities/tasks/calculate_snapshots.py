import logging

from django.conf import settings
from django.utils import timezone

from core.celery_config import app
from portfolios.models import Portfolio
from securities.security_performance_list import (
    get_all_security_performances_of_a_portfolio,
)

logger = logging.getLogger('django')


@app.task(
    name='calculate_snapshots',
    routing_key=settings.SECURITIES_ROUTING_KEY,
    soft_time_limit=30 * 60,
)
def calculate_snapshots():
    target_datetime = timezone.now()
    for portfolio in Portfolio.objects.all():
        get_all_security_performances_of_a_portfolio(
            portfolio, target_datetime, include_sold=False
        )
