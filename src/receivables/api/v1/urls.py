from django.urls import path

from receivables.api.v1.views import PortfolioReceivablesListAPIView

app_name = 'v1.receivables'

urlpatterns = [
    path(
        '',
        PortfolioReceivablesListAPIView.as_view(),
        name='receivables-list',
    ),
]
