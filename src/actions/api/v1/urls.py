from django.urls import path

from actions.api.v1.views import AllPortfolioActionsListAPIView

app_name = 'v1.actions'

urlpatterns = [
    path(
        '',
        AllPortfolioActionsListAPIView.as_view(),
        name='actions-list',
    ),
]
