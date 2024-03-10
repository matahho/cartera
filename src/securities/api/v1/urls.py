from core.routers import NoPutRouter

from securities.api.v1.views.security_performance import SecurityViewSet

app_name = 'v1.security_performance'

router = NoPutRouter()

router.register('', SecurityViewSet, 'security')

urlpatterns = router.urls
