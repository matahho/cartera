from django.apps import AppConfig

from core.celery_register_task import register_tasks


class BalanceConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'balance'

    def ready(self):
        register_tasks(self.name)
