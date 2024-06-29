from django.urls import path

from actions.api.v1.views.bulk_deposit_views import BulkDepositCreateAPIView
from actions.api.v1.views.all_portfolio_actions_views import (
    AllPortfolioActionsListAPIView,
)
from actions.api.v1.views.aggregated_debtor_creditor_views import (
    AggregatedDebtorCreditorAPIView,
)

app_name = 'v1.actions'

urlpatterns = [
    path(
        '',
        AllPortfolioActionsListAPIView.as_view(),
        name='actions-list',
    ),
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
]
