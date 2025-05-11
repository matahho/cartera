from core.routers import NoPutRouter
from securities.api.v1.views.options import PortfolioOptionsViewSet
from securities.api.v1.views.security_performance import SecurityViewSet

app_name = 'v1.security_performance'

router = NoPutRouter()

router.register('', SecurityViewSet, 'security')

router.register('options', PortfolioOptionsViewSet, basename='options')

urlpatterns = router.urls
