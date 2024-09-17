from portfolios.models.preferences import PortfolioPreferencesLog
from xtra.ttl_cache import ttl_cache


@ttl_cache(ttl_in_seconds=60)
def get_portfolio_preferences(portfolio, date):
    preferences = (
        PortfolioPreferencesLog.objects.filter(
            portfolio=portfolio, created__date__lte=date
        )
        .order_by('-created')
        .first()
    )
    if not preferences:
        return PortfolioPreferencesLog.get_default_in_memory(portfolio=portfolio)
    return preferences
