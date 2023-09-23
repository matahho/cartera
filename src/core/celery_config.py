from __future__ import absolute_import, unicode_literals

from pathlib import Path

import dotenv
from celery import Celery
from django.conf import settings

dotenv.read_dotenv(Path(__file__).resolve().parent.parent.parent)

app = Celery('cartera')


class CarteraCeleryRouter:
    _cache = {}

    @staticmethod
    def route_task(name, args, kwargs, options, task=None, **kw):
        if name in CarteraCeleryRouter._cache:
            return CarteraCeleryRouter._cache[name]

        route_info = {
            'routing_key': settings.DEFAULT_ROUTING_KEY,
            'queue': settings.CELERY_TASK_DEFAULT_QUEUE,
        }
        defined_rk = options.get('routing_key')
        if defined_rk:
            for queue in settings.CELERY_TASK_QUEUES:
                if queue.routing_key == defined_rk:
                    route_info = {'routing_key': defined_rk, 'queue': queue.name}
                    CarteraCeleryRouter._cache[name] = route_info
                    return route_info

        CarteraCeleryRouter._cache[name] = route_info
        return route_info


# Using a string here means the worker doesn't have to serialize
# the configuration object to child processes.
# - namespace='CELERY' means all celery-related configuration keys
#   should have a `CELERY_` prefix.
app.config_from_object('django.conf:settings', namespace='CELERY')
# Load task modules from all registered Django app configs.
app.autodiscover_tasks(lambda: settings.INSTALLED_APPS)
app.conf.update({'task_routes': CarteraCeleryRouter.route_task})
