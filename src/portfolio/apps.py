from django.apps import AppConfig

from core.celery_register_task import register_tasks


class PortfolioConfig(AppConfig):
    name = 'portfolio'

    def ready(self):
        register_tasks(self.name)
