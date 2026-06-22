import datetime
import logging

from django.conf import settings
from django.utils import timezone

from accounts import statistics_management
from accounts.analyzer import PortfolioManagerPerformanceAnalyzer
from accounts.models import User
from accounts.models.statistics import PortfolioManagerStatistics
from actions.models import BaseAction
from core.celery_config import app
from core.redis import redis_db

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
    analyzer.calculate_all()
    if analyzer.nav_components is not None:
        PortfolioManagerStatistics.objects.update_or_create(
            portfolio_manager=analyzer.portfolio_manager,
            date=date,
            defaults={
                'total_nav': analyzer.nav_components.total_nav,
                'total_nav_minus_commission': analyzer.nav_components.total_nav_minus_commission,
                'twrr': analyzer.twrr,
                'monthly_twrr': analyzer.monthly_twrr,
                'annual_twrr': analyzer.annual_twrr,
                'daily_twrr': analyzer.daily_twrr,
                'gain': analyzer.gain,
                'daily_gain': analyzer.daily_gain,
                'monthly_gain': analyzer.monthly_gain,
                'annual_gain': analyzer.annual_gain,
                'aum': analyzer.nav_components.aum,
                'aum_minus_commission': analyzer.nav_components.aum_minus_commission,
                'balance': analyzer.nav_components.balance,
                'value_of_derivatives': analyzer.nav_components.value_of_derivatives,
                'value_of_stocks': analyzer.nav_components.value_of_stocks,
                'value_of_receivables': analyzer.nav_components.value_of_receivables,
            },
        )
    else:
        logger.info(
            f'Skip saving statistics for portfolio manager {portfolio_manager_id} as it does not have  a valid data'
        )


@app.task(
    name='recalculate_portfolio_manager_statistics_task',
    routing_key=settings.ACCOUNTS_ROUTING_KEY,
    soft_time_limit=5 * 60,
)
def recalculate_portfolio_manager_statistics(portfolio_manager_enigma_id):
    portfolio_manager = User.objects.get(enigma_id=portfolio_manager_enigma_id)
    dates = statistics_management.get_and_flush_portfolio_manager_recalculation_dates(
        portfolio_manager.enigma_id
    )
    if not dates:
        return
    start_date = min(dates)
    day = start_date
    today = timezone.now().date()
    while day <= today:
        calculate_portfolio_manager_statistics_for_a_date.delay(
            portfolio_manager_enigma_id, day.strftime(settings.DATE_STR_FORMAT)
        )
        day += datetime.timedelta(days=1)

    first_action = (
        BaseAction.objects.filter(portfolio__portfolio_manager=portfolio_manager)
        .order_by('datetime')
        .first()
    )

    PortfolioManagerStatistics.objects.filter(
        portfolio_manager=portfolio_manager, date__lt=first_action.datetime.date()
    ).delete()


@app.task(
    name='recalculate_all_portfolio_managers_statistics_task',
    routing_key=settings.ACCOUNTS_ROUTING_KEY,
    soft_time_limit=5 * 60,
)
def recalculate_all_portfolio_managers_statistics():
    for user in User.objects.all():
        if (
            redis_db.llen(
                statistics_management.get_portfolio_manager_statistics_recalculation_redis_key(
                    user.enigma_id
                )
            )
            > 0
        ):
            recalculate_portfolio_manager_statistics.delay(user.enigma_id)
