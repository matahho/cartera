from actions.investment_yields.api.v1.views import YieldViewSet
from core.routers import NoPutRouter

app_name = 'v1.yield'

router = NoPutRouter()

router.register('', YieldViewSet, 'yield')

urlpatterns = router.urls
