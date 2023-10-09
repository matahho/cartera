from portfolio.api.permissions import IsManagerOfThePortfolio


class ActionBaseViewMixin:
    permission_classes = [IsManagerOfThePortfolio]

    lookup_field = 'uuid'
    lookup_url_kwarg = 'uuid'

    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .filter(
                portfolio=self.request.portfolio,
            )
        )
