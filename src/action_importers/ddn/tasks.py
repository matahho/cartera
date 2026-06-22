import logging
from django.conf import settings
from action_importers.trade_import_handler import TradeImportHandler
from action_importers.ddn.models import DDNImportRequest
from core.celery_config import app

logger = logging.getLogger('django')


@app.task(
    name='execute_ddn_import_request',
    routing_key=settings.IMPORTERS_ROUTING_KEY,
    soft_time_limit=60 * 60,
)
def execute_import_ddn_request_task(ddn_request_id):
    logger.info(f'Start DDN Import Execution with ID: {ddn_request_id}')
    ddn_request = DDNImportRequest.objects.get(id=ddn_request_id)
    ddn_handler = TradeImportHandler(ddn_request)
    ddn_handler.execute()
    logger.info(f'Done Execution of DDN Request with ID: {ddn_request_id}')
