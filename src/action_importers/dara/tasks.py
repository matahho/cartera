import logging
from django.conf import settings
from action_importers.dara.dara_handler import DaraHandler
from action_importers.dara.models import DaraImportRequest
from core.celery_config import app

logger = logging.getLogger('django')


@app.task(
    name='execute_dara_import_request',
    routing_key=settings.IMPORTERS_ROUTING_KEY,
    soft_time_limit=20 * 60,
)
def execute_import_dara_request_task(dara_request_id):
    logger.info(f'Start Dara Import Execution with ID: {dara_request_id}')
    dara_request = DaraImportRequest.objects.get(id=dara_request_id)
    dara_handler = DaraHandler(dara_request)
    dara_handler.execute()
    logger.info(f'Done Execution of Dara Request with ID: {dara_request_id}')
