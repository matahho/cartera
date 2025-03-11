from action_importers.dara.api.v1.views import DaraImportRequestsViewSet
from core.routers import NoPutRouter

app_name = 'v1.ddn'

router = NoPutRouter()

router.register('', DaraImportRequestsViewSet, 'dara-import-requests')

urlpatterns = router.urls
