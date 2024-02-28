import datetime
import logging

from django.conf import settings

from accounts.analyzer import PortfolioManagerPerformanceAnalyzer
from accounts.models.statistics import PortfolioManagerStatistics
from core.celery_config import app

logger = logging.getLogger('django')


@app.task(
    name='calculate_today_portfolio_manager_statistics',
    routing_key=settings.ACCOUNTS_ROUTING_KEY,
    soft_time_limit=5 * 60,
)
def calculate_today_portfolio_manager_statistics(portfolio_manager_id):
    date_str = datetime.datetime.today().strftime(settings.DATE_STR_FORMAT)
    calculate_portfolio_manager_statistics_for_a_date(portfolio_manager_id, date_str)


@app.task(
    name='update_all_portfolio_managers_statistics',
    soft_time_limit=5 * 60,
)
def update_all_portfolio_managers_statistics():
    from accounts.models import User

    all_portfolio_mangers = User.objects.all()
    for portfolio_manager in all_portfolio_mangers:
        calculate_today_portfolio_manager_statistics.delay(portfolio_manager.enigma_id)


@app.task(
    name='calculate_portfolio_manager_statistics_for_a_date',
    routing_key=settings.ACCOUNTS_ROUTING_KEY,
    soft_time_limit=5 * 60,
)
def calculate_portfolio_manager_statistics_for_a_date(portfolio_manager_id, date_str):
    from accounts.models import User

    portfolio_manager = User.objects.get(enigma_id=portfolio_manager_id)
    date = datetime.datetime.strptime(date_str, settings.DATE_STR_FORMAT).date()
    analyzer = PortfolioManagerPerformanceAnalyzer(portfolio_manager, target_date=date)
    if analyzer.nav_calculator.total_nav is not None:
        PortfolioManagerStatistics.objects.update_or_create(
            portfolio_manager=analyzer.portfolio_manager,
            date=date,
            defaults={
                'total_nav': analyzer.nav_calculator.total_nav,
                'twrr': analyzer.twrr,
                'monthly_twrr': analyzer.monthly_twrr,
                'annual_twrr': analyzer.annual_twrr,
                'daily_twrr': analyzer.daily_twrr,
                'gain': analyzer.gain,
                'daily_gain': analyzer.daily_gain,
                'monthly_gain': analyzer.monthly_gain,
                'annual_gain': analyzer.annual_gain,
                'aum': analyzer.nav_calculator.aum,
                'balance': analyzer.nav_calculator.balance,
                'value_of_securities': analyzer.nav_calculator.value_of_securities,
                'value_of_receivables': analyzer.nav_calculator.value_of_receivables,
            },
        )
    else:
        logger.info(
            f'Skip saving statistics for portfolio manager {portfolio_manager_id} as it does not have  a valid data'
        )
