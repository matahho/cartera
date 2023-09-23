import logging

from celery.app.task import Task

from core.celery_config import app
from core.utils.get_class import get_classes

logger = logging.getLogger(__name__)


def register_tasks(module_name):
    try:
        for cls in get_classes(f'{module_name}.tasks', Task):
            if getattr(cls, 'task_base_class', False):
                continue

            app.register_task(cls())
    except ModuleNotFoundError:
        pass
    except Exception:  # NOQA
        logger.exception('Error registering tasks ...')
