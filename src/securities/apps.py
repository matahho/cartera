from django.apps import AppConfig

from core.celery_register_task import register_tasks


class SecuritiesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'securities'

    def ready(self):
        register_tasks(self.name)
