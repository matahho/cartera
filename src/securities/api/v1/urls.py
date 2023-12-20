from rest_framework.routers import SimpleRouter

from securities.api.v1.views.security_performance import SecurityViewSet

app_name = 'v1.security_performance'

router = SimpleRouter()

router.register('', SecurityViewSet, 'security')

urlpatterns = router.urls
