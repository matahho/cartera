from actions.api.filters import AllActionsFilter


class PortfolioManagerAllActionsFilter(AllActionsFilter):
    def _get_default_filter(self):
        return {'portfolio__portfolio_manager': self.request.user}
