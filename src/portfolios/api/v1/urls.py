from django.urls import path, include

from core.routers import NoPutRouter
from portfolios.api.v1.views import PortfolioViewSet
from portfolios.api.v1.views.filtered_performance_chart import (
    FilteredPerformanceChartViewSet,
)
from portfolios.api.v1.views.full_export import PortfolioFullExportViewSet
from portfolios.api.v1.views.portfolio_fiscal_year import PortfolioFiscalYearViewSet
from portfolios.api.v1.views.portfolio_statistics import (
    PerformanceChartViewSet,
    PortfolioAUMSummaryAPIView,
    PortfolioStatisticsViewSet,
)
from portfolios.api.v1.views.portfolio_with_statistics import (
    PortfolioWithStatisticsListAPIView,
)
from portfolios.api.v1.views.preferences import PortfolioPreferenceCreateRetrieveAPIView

app_name = 'v1.portfolio'

router = NoPutRouter()

router.register('', PortfolioViewSet, 'portfolio')

performance_chart_router = NoPutRouter()

performance_chart_router.register(
    '',
    PerformanceChartViewSet,
    basename='performance',
)
filtered_performance_chart_router = NoPutRouter()

filtered_performance_chart_router.register(
    '',
    FilteredPerformanceChartViewSet,
    basename='filtered-performance',
)
statistics_router = NoPutRouter()
statistics_router.register(r'', PortfolioStatisticsViewSet, basename='statistics')

full_export_router = NoPutRouter()
full_export_router.register(r'', PortfolioFullExportViewSet, basename='full-export')

fiscal_year_router = NoPutRouter()
fiscal_year_router.register(r'', PortfolioFiscalYearViewSet, basename='fiscal-years')


urlpatterns = [
    path('<uuid:portfolio_uuid>/full-export/', include(full_export_router.urls)),
    path('<uuid:portfolio_uuid>/statistics/', include(statistics_router.urls)),
    path('<uuid:portfolio_uuid>/fiscal-years/', include(fiscal_year_router.urls)),
    path(
        '<uuid:portfolio_uuid>/commissions/cashbacks/',
        include('commissions.cashbacks.api.v1.urls'),
    ),
    path(
        'with-statistics/',
        PortfolioWithStatisticsListAPIView.as_view(),
        name='with-statistics-list',
    ),
    path(
        '<uuid:portfolio_uuid>/aum-summary/',
        PortfolioAUMSummaryAPIView.as_view(),
        name='aum-summary',
    ),
    path(
        '<uuid:portfolio_uuid>/actions/',
        include('actions.api.v1.urls', namespace='actions'),
    ),
    path(
        '<uuid:portfolio_uuid>/deposits/',
        include('actions.deposits.api.v1.urls', namespace='deposit'),
    ),
    path(
        '<uuid:portfolio_uuid>/withdrawals/',
        include('actions.withdrawals.api.v1.urls', namespace='withdrawal'),
    ),
    path(
        '<uuid:portfolio_uuid>/buys/',
        include('actions.buys.api.v1.urls', namespace='buy'),
    ),
    path(
        '<uuid:portfolio_uuid>/sales/',
        include('actions.sales.api.v1.urls', namespace='sale'),
    ),
    path(
        '<uuid:portfolio_uuid>/capital-raises/',
        include('actions.capital_raise.api.v1.urls', namespace='capital-raises'),
    ),
    path(
        '<uuid:portfolio_uuid>/checkouts/',
        include(('actions.checkouts.api.v1.urls', 'checkouts'), namespace='checkouts'),
    ),
    path(
        '<uuid:portfolio_uuid>/dps/',
        include('actions.dps.api.v1.urls', namespace='dps'),
    ),
    path(
        '<uuid:portfolio_uuid>/portfolio-manager-commissions/',
        include(
            'actions.portfolio_manager_commissions.api.v1.urls',
            namespace='portfolio-manager-commissions',
        ),
    ),
    path(
        '<uuid:portfolio_uuid>/receivable-transfers/',
        include(
            'actions.receivable_transfers.api.v1.urls', namespace='receivable-transfers'
        ),
    ),
    path(
        '<uuid:portfolio_uuid>/financial-costs/',
        include(
            'actions.financial_costs.api.v1.urls',
            namespace='financial-costs',
        ),
    ),
    path(
        '<uuid:portfolio_uuid>/security-deposits/',
        include('actions.security_deposits.api.v1.urls', namespace='security-deposits'),
    ),
    path(
        '<uuid:portfolio_uuid>/security-withdrawals/',
        include(
            'actions.security_withdrawals.api.v1.urls', namespace='security-withdrawals'
        ),
    ),
    path(
        '<uuid:portfolio_uuid>/stock-right-usages/',
        include(
            'actions.stock_right_usages.api.v1.urls',
            namespace='stock-right-usages',
        ),
    ),
    path(
        '<uuid:portfolio_uuid>/denied-stock-right-usages/',
        include(
            'actions.denied_stock_right_usages.api.v1.urls',
            namespace='denied-stock-right-usages',
        ),
    ),
    path(
        '<uuid:portfolio_uuid>/stock-right-dismissals/',
        include(
            'actions.stock_right_dismissals.api.v1.urls',
            namespace='stock-right-dismissals',
        ),
    ),
    path(
        '<uuid:portfolio_uuid>/option-settlements/',
        include(
            'actions.option_settlements.api.v1.urls',
            namespace='option-settlements',
        ),
    ),
    path(
        '<uuid:portfolio_uuid>/underwrites/',
        include(
            'actions.underwrites.api.v1.urls',
            namespace='underwrite',
        ),
    ),
    path(
        '<uuid:portfolio_uuid>/incomes/',
        include(
            'actions.income.api.v1.urls',
            namespace='incomes',
        ),
    ),
    path(
        '<uuid:portfolio_uuid>/cost-amendments/',
        include(
            'actions.cost_amendments.api.v1.urls',
            namespace='cost-amendments',
        ),
    ),
    path(
        '<uuid:portfolio_uuid>/preferences/',
        PortfolioPreferenceCreateRetrieveAPIView.as_view(),
        name='preferences',
    ),
    path(
        '<uuid:portfolio_uuid>/securities/',
        include('securities.api.v1.urls', namespace='securities'),
    ),
    path(
        '<uuid:portfolio_uuid>/receivables/',
        include('receivables.api.v1.urls', namespace='receivables'),
    ),
    path(
        '<uuid:portfolio_uuid>/yields/',
        include('actions.investment_yields.api.v1.urls', namespace='yield'),
    ),
    path(
        '<uuid:portfolio_uuid>/ddn-imports/',
        include(
            'action_importers.ddn.api.v1.urls',
            namespace='ddn-import-requests',
        ),
    ),
    path(
        '<uuid:portfolio_uuid>/dara-imports/',
        include('action_importers.dara.api.v1.urls', namespace='dara-import-requests'),
    ),
    path(
        '<uuid:portfolio_uuid>/broker-importers/',
        include(
            'action_importers.brokers_importers.api.v1.urls', namespace='broker-imports'
        ),
    ),
    path('', include(router.urls)),
    path(
        '<uuid:portfolio_uuid>/performance-chart/',
        include(performance_chart_router.urls),
    ),
    path(
        '<uuid:portfolio_uuid>/filtered-performance-chart/',
        include(filtered_performance_chart_router.urls),
    ),
]
