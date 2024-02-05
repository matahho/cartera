from rest_framework.routers import SimpleRouter

from actions.dps.api.v1.views import DPSViewSet

app_name = 'v1.dps'

router = SimpleRouter()

router.register('', DPSViewSet, 'dps')

urlpatterns = router.urls
