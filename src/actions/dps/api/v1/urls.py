from core.routers import NoPutRouter

from actions.dps.api.v1.views import DPSViewSet

app_name = 'v1.dps'

router = NoPutRouter()

router.register('', DPSViewSet, 'dps')

urlpatterns = router.urls
