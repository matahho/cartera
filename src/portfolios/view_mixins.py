from accounts.permissions import HasCarteraAccess
from portfolios.api.permissions import IsManagerOfThePortfolio


class BasePortfolioViewMixin:
    permission_classes = [HasCarteraAccess, IsManagerOfThePortfolio]

    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .filter(
                portfolio=self.request.portfolio,
            )
        )
