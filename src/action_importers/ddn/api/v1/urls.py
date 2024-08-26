from action_importers.ddn.api.v1.views import DDNImportRequestsViewSet
from core.routers import NoPutRouter

app_name = 'v1.ddn'

router = NoPutRouter()

router.register('', DDNImportRequestsViewSet, 'ddn-import-requests')

urlpatterns = router.urls
