from django.contrib import admin
from django.contrib.auth.admin import GroupAdmin
from django.contrib.auth.models import Group, Permission
from django.utils import translation
from django_celery_beat.admin import (
    CrontabScheduleAdmin,
    ClockedScheduleAdmin,
    PeriodicTaskAdmin,
)
from django_celery_beat.models import (
    ClockedSchedule,
    CrontabSchedule,
    IntervalSchedule,
    PeriodicTask,
    SolarSchedule,
)


class MarketAdminSite(admin.AdminSite):
    site_header = 'Cartera Market administration'
    site_title = 'Cartera Market site admin'
    ADMIN_GROUP_NAME = 'market'

    def has_permission(self, request):
        has_permission = super().has_permission(request)
        if has_permission:
            return (
                request.user.is_superuser
                or Group.objects.filter(
                    user=request.user, name=self.ADMIN_GROUP_NAME
                ).exists()
            )

        return False

    def each_context(self, request):
        with translation.override('en'):
            return super().each_context(request)

    def get_urls(self):
        with translation.override('en'):
            return super().get_urls()


class SuperUserAdminSite(admin.AdminSite):
    site_header = 'Cartera Super User administration'
    site_title = 'Cartera Super User site admin'

    def has_permission(self, request):
        return super().has_permission(request) and request.user.is_superuser


market_admin_site = MarketAdminSite(name='Market Admin')
superuser_admin_site = SuperUserAdminSite(name='Superuser Admin')
superuser_admin_site.register(Group, GroupAdmin)
superuser_admin_site.register(Permission)

superuser_admin_site.register(IntervalSchedule)
superuser_admin_site.register(CrontabSchedule, CrontabScheduleAdmin)
superuser_admin_site.register(SolarSchedule)
superuser_admin_site.register(ClockedSchedule, ClockedScheduleAdmin)
superuser_admin_site.register(PeriodicTask, PeriodicTaskAdmin)
