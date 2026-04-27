import logging
from django.conf import settings
from action_importers.trade_import_handler import TradeImportHandler
from action_importers.brokers_importers.models import BrokerTradeImportRequest
from core.celery_config import app

logger = logging.getLogger('django')


@app.task(
    name='execute_broker_trade_import_request',
    routing_key=settings.IMPORTERS_ROUTING_KEY,
    soft_time_limit=20 * 60,
)
def execute_import_broker_trade_request_task(broker_trade_request_id):
    logger.info(
        f'Start Broker Trade Import Execution with ID: {broker_trade_request_id}'
    )
    request = BrokerTradeImportRequest.objects.get(id=broker_trade_request_id)
    handler = TradeImportHandler(request)
    handler.execute()
    logger.info(
        f'Done Execution of Broker Trade Request with ID: {broker_trade_request_id}'
    )
