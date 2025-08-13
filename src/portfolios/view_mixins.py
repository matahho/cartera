from accounts.permissions import HasCarteraAccess
from portfolios.api.permissions import (
    HasCorrectPortfolioAccess,
)


class BasePortfolioViewMixin:
    permission_classes = [HasCarteraAccess, HasCorrectPortfolioAccess]

    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .filter(
                portfolio=self.request.portfolio,
            )
        )
