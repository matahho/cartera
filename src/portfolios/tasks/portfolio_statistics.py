from django.conf import settings
from django.utils import timezone

from core.celery_config import app
from portfolios.models import PortfolioStatistics
from portfolios.portfolio_analyzer import PortfolioAnalyzer


@app.task(
    name='calculate_portfolio_statistics_task',
    routing_key=settings.PORTFOLIO_ROUTING_KEY,
    soft_time_limit=5 * 60,
)
def calculate_portfolio_statistics_task(portfolio_id):
    from portfolios.models import Portfolio

    portfolio = Portfolio.objects.get(id=portfolio_id)
    analyzer = PortfolioAnalyzer(portfolio)

    PortfolioStatistics.objects.update_or_create(
        portfolio=analyzer.portfolio,
        date=timezone.now().date(),
        defaults={
            'units': analyzer.units,
            'nav_per_unit': analyzer.nav_per_unit,
            'aum': analyzer.aum,
            'twrr': analyzer.twrr,
            'mwrr': analyzer.mwrr,
            'monthly_mwrr': analyzer.monthly_mwrr,
            'monthly_twrr': analyzer.monthly_twrr,
            'annual_mwrr': analyzer.annual_mwrr,
            'annual_twrr': analyzer.annual_twrr,
            'daily_twrr': analyzer.daily_twrr,
            'value_of_securities': analyzer.value_of_securities,
        },
    )


@app.task(
    name='update_all_portfolio_statistics',
    soft_time_limit=5 * 60,
)
def update_all_portfolio_statistics():
    from portfolios.models import Portfolio

    all_portfolios = Portfolio.objects.all()
    for portfolio in all_portfolios:
        calculate_portfolio_statistics_task.delay(portfolio.id)
