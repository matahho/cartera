from django.urls import path

from core.routers import NoPutRouter
from securities.api.v1.views.options import PortfolioOptionsListAPIView
from securities.api.v1.views.security_performance import SecurityViewSet

app_name = 'v1.security_performance'

router = NoPutRouter()

router.register('', SecurityViewSet, 'security')

urlpatterns = [
    path(
        'options/',
        PortfolioOptionsListAPIView.as_view(),
        name='options',
    ),
] + router.urls
