from core.routers import NoPutRouter

from actions.underwrites.api.v1.views.underwrite import UnderwriteViewSet

app_name = 'v1.underwrite'

router = NoPutRouter()

router.register('', UnderwriteViewSet, 'underwrite')

urlpatterns = router.urls
