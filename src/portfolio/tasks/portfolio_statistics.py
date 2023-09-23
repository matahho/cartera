from celery import Task
from django.conf import settings

from portfolio.portfolio_analyzer import PortfolioAnalyzer


class CalculatePortfolioStatisticsTask(Task):
    name = 'calculate_portfolio_statistics_task'
    routing_key = settings.SECURITY_AGGREGATION_ROUTING_KEY
    soft_time_limit = 5 * 60

    def run(self, portfolio):
        analyzer = PortfolioAnalyzer(portfolio)
        analyzer.persist_data()
