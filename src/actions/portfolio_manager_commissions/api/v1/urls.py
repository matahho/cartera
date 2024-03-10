from core.routers import NoPutRouter

from actions.portfolio_manager_commissions.api.v1.views import (
    PortfolioManagerCommissionViewSet,
)

app_name = 'v1.portfolio_manager_commissions'

router = NoPutRouter()

router.register('', PortfolioManagerCommissionViewSet, 'portfolio-manager-commissions')

urlpatterns = router.urls
