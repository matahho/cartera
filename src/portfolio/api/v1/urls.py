from django.urls import path

from rest_framework.routers import SimpleRouter

from portfolio.api.v1.views import PortfolioViewSet

app_name = 'v1.portfolio'

router = SimpleRouter()

router.register('', PortfolioViewSet, 'portfolio')

urlpatterns = router.urls
