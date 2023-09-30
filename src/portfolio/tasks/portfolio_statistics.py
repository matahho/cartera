from django.conf import settings

from core.celery_config import app
from portfolio.portfolio_analyzer import PortfolioAnalyzer


@app.task(
    name='calculate_portfolio_statistics_task',
    routing_key=settings.SECURITY_AGGREGATION_ROUTING_KEY,
    soft_time_limit=5 * 60,
)
def calculate_portfolio_statistics_task(portfolio_id):
    from portfolio.models import Portfolio

    portfolio = Portfolio.objects.get(id=portfolio_id)
    analyzer = PortfolioAnalyzer(portfolio)
    analyzer.persist_data()
