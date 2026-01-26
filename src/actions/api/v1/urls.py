from django.urls import path, include

from actions.api.v1.views.action_type_list import ActionTypeListAPIView
from actions.api.v1.views.bulk_deposit_views import BulkDepositCreateAPIView
from actions.api.v1.views.all_portfolio_actions_views import (
    AllPortfolioActionsViewSet,
)
from actions.api.v1.views.aggregated_debtor_creditor_views import (
    AggregatedDebtorCreditorAPIView,
)
from core.routers import NoPutRouter

app_name = 'v1.actions'

router = NoPutRouter()

router.register(r'', AllPortfolioActionsViewSet, basename='actions')

urlpatterns = [
    path(
        'aggregated-debtor-creditor/',
        AggregatedDebtorCreditorAPIView.as_view(),
        name='aggregated-debtor-creditor',
    ),
    path(
        'bulk-deposit/',
        BulkDepositCreateAPIView.as_view(),
        name='bulk-deposit',
    ),
    path(
        'action-types/',
        ActionTypeListAPIView.as_view(),
        name='action-types',
    ),
    path('', include(router.urls)),
]
