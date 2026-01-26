from core.celery_config import app
from django.conf import settings
from xtra.market_data_cache_service import MarketIndicesDataPopulator


@app.task(
    name='update_all_market_indices_in_cache',
    routing_key=settings.CELERY_TASK_DEFAULT_QUEUE,
    soft_time_limit=60 * 10,
    bind=True,
    autoretry_for=(Exception,),
    retry_kwargs={'max_retries': 2},
    retry_backoff=60,
)
def update_all_market_indices_in_cache_task(self):
    populator = MarketIndicesDataPopulator()
    populator.populate_data()
