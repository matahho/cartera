from core.celery_config import app
from xtra.coin_and_usd_cache_service import CoinAndUSDDataPopulator


@app.task(
    name='update_coin_and_usd_data_in_cache_task',
    soft_time_limit=60 * 10,
    bind=True,
    autoretry_for=(Exception,),
    retry_kwargs={'max_retries': 2},
    retry_backoff=60,
)
def update_coin_and_usd_data_in_cache_task(self):
    populator = CoinAndUSDDataPopulator()
    populator.populate_data()
