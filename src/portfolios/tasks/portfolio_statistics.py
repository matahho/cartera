import datetime
import logging

from django.conf import settings
from django.utils import timezone

from actions.models import BaseAction
from core.celery_config import app
from core.redis import redis_db
from portfolios import statistics_management
from portfolios.models import PortfolioStatistics, Portfolio
from portfolios.portfolio_analyzer import PortfolioPerformanceAnalyzer
from portfolios.calculation_contexts.portfolio_calculation_context import (
    CalculationContext,
)
from securities.price_v2 import Price
from securities.security_aggregation import SecurityAggregation

logger = logging.getLogger('django')


@app.task(
    name='calculate_portfolio_statistics_for_a_date_task',
    routing_key=settings.PORTFOLIO_ROUTING_KEY,
    soft_time_limit=5 * 60,
)
def calculate_portfolio_statistics_task_for_a_date(portfolio_id, date_str):
    from portfolios.models import Portfolio

    portfolio = Portfolio.objects.get(id=portfolio_id)
    date = datetime.datetime.strptime(date_str, settings.DATE_STR_FORMAT).date()
    analyzer = PortfolioPerformanceAnalyzer(portfolio, date)
    analyzer.calculate_all()

    PortfolioStatistics.objects.update_or_create(
        portfolio=analyzer.portfolio,
        date=date,
        defaults={
            'units': analyzer.nav_components.units,
            'total_nav': analyzer.nav_components.total_nav,
            'total_nav_minus_commission': analyzer.nav_components.total_nav_minus_commission,
            'aum': analyzer.nav_components.aum,
            'aum_minus_commission': analyzer.nav_components.aum_minus_commission,
            'value_of_stocks': analyzer.nav_components.value_of_stocks,
            'value_of_derivatives': analyzer.nav_components.value_of_derivatives,
            'value_of_receivables': analyzer.nav_components.value_of_receivables,
            'twrr': analyzer.twrr,
            'mwrr': analyzer.mwrr,
            'monthly_mwrr': analyzer.monthly_mwrr,
            'monthly_twrr': analyzer.monthly_twrr,
            'annual_mwrr': analyzer.annual_mwrr,
            'annual_twrr': analyzer.annual_twrr,
            'daily_twrr': analyzer.daily_twrr,
            'daily_mwrr': analyzer.daily_mwrr,
            'gain': analyzer.gain,
            'daily_gain': analyzer.daily_gain,
            'monthly_gain': analyzer.monthly_gain,
            'annual_gain': analyzer.annual_gain,
            'average_capital': analyzer.average_capital,
            'fiscal_year_twrr': analyzer.fiscal_year_twrr,
            'fiscal_year_mwrr': analyzer.fiscal_year_mwrr,
            'fiscal_year_gain': analyzer.fiscal_year_gain,
        },
    )


@app.task(
    name='calculate_today_portfolio_statistics_task',
    routing_key=settings.PORTFOLIO_ROUTING_KEY,
    soft_time_limit=5 * 60,
)
def calculate_today_portfolio_statistics_task(portfolio_id):
    date_str = datetime.datetime.today().strftime(settings.DATE_STR_FORMAT)
    calculate_portfolio_statistics_task_for_a_date(portfolio_id, date_str)


@app.task(
    name='update_all_portfolio_statistics',
    soft_time_limit=5 * 60,
)
def update_all_portfolio_statistics():
    from portfolios.models import Portfolio

    all_portfolios = Portfolio.objects.all()
    for portfolio in all_portfolios:
        calculate_today_portfolio_statistics_task.delay(portfolio.id)


@app.task(
    name='recalculate_portfolio_statistics_from_a_date',
    routing_key=settings.PORTFOLIO_ROUTING_KEY,
    soft_time_limit=30 * 60,
)
def recalculate_portfolio_statistics_from_a_date(
    portfolio_id, start_date_str, max_days=3650
):
    portfolio = Portfolio.objects.get(id=portfolio_id)
    first_action = (
        BaseAction.objects.filter(portfolio_id=portfolio.id)
        .order_by('datetime')
        .first()
    )
    if first_action:
        PortfolioStatistics.objects.filter(
            portfolio_id=portfolio.id, date__lt=first_action.datetime.date()
        ).delete()
    else:
        PortfolioStatistics.objects.filter(portfolio_id=portfolio.id).delete()
        return

    start_date = datetime.datetime.strptime(
        start_date_str, settings.DATE_STR_FORMAT
    ).date()
    day = start_date
    today = timezone.now().date()
    all_time_owned_securities = (
        SecurityAggregation.get_all_time_owned_securities_of_a_portfolio(portfolio)
    )
    price = Price()
    logger.info('Start Prewarming price cache')
    price.clear_prefetched_close_price_cache()
    logger.info('Prewarming price cache done')
    calculation_context = CalculationContext(
        portfolio=portfolio,
        target_datetime=timezone.now(),
    )
    price.prewarm_close_price_cache(
        security_enigma_ids=[item.enigma_id for item in all_time_owned_securities],
        start_date=calculation_context.portfolio_start_datetime.date(),
        end_date=today,
    )
    stat_objs = []
    counter = 0
    while day <= today and counter < max_days:
        counter += 1
        logger.info((today - day).days)
        analyzer = PortfolioPerformanceAnalyzer(
            portfolio,
            day,
            calculation_context,
        )
        analyzer.calculate_all()
        stat_objs.append(
            PortfolioStatistics(
                portfolio=analyzer.portfolio,
                date=day,
                units=analyzer.nav_components.units,
                total_nav=analyzer.nav_components.total_nav,
                total_nav_minus_commission=analyzer.nav_components.total_nav_minus_commission,
                aum=analyzer.nav_components.aum,
                aum_minus_commission=analyzer.nav_components.aum_minus_commission,
                value_of_stocks=analyzer.nav_components.value_of_stocks,
                value_of_stocks_minus_commission=analyzer.nav_components.value_of_stocks_minus_commission,
                value_of_derivatives=analyzer.nav_components.value_of_derivatives,
                value_of_receivables=analyzer.nav_components.value_of_receivables,
                twrr=analyzer.twrr,
                mwrr=analyzer.mwrr,
                monthly_mwrr=analyzer.monthly_mwrr,
                monthly_twrr=analyzer.monthly_twrr,
                annual_mwrr=analyzer.annual_mwrr,
                annual_twrr=analyzer.annual_twrr,
                daily_twrr=analyzer.daily_twrr,
                daily_mwrr=analyzer.daily_mwrr,
                gain=analyzer.gain,
                daily_gain=analyzer.daily_gain,
                monthly_gain=analyzer.monthly_gain,
                annual_gain=analyzer.annual_gain,
                average_capital=analyzer.average_capital,
                fiscal_year_twrr=analyzer.fiscal_year_twrr,
                fiscal_year_mwrr=analyzer.fiscal_year_mwrr,
                fiscal_year_gain=analyzer.fiscal_year_gain,
                modified=timezone.now(),
            )
        )
        day += datetime.timedelta(days=1)
    PortfolioStatistics.objects.bulk_create(
        stat_objs,
        update_conflicts=True,
        unique_fields=['portfolio_id', 'date'],
        update_fields=[
            'units',
            'total_nav',
            'total_nav_minus_commission',
            'aum',
            'aum_minus_commission',
            'value_of_stocks',
            'value_of_stocks_minus_commission',
            'value_of_derivatives',
            'value_of_receivables',
            'twrr',
            'mwrr',
            'monthly_mwrr',
            'monthly_twrr',
            'annual_mwrr',
            'annual_twrr',
            'daily_twrr',
            'daily_mwrr',
            'gain',
            'daily_gain',
            'monthly_gain',
            'annual_gain',
            'average_capital',
            'fiscal_year_twrr',
            'fiscal_year_mwrr',
            'fiscal_year_gain',
            'modified',
        ],
    )


@app.task(
    name='recalculate_portfolio_statistics_task',
    routing_key=settings.PORTFOLIO_ROUTING_KEY,
    soft_time_limit=30 * 60,
)
def recalculate_portfolio_statistics(portfolio_id):
    portfolio = Portfolio.objects.get(id=portfolio_id)
    dates = statistics_management.get_and_flush_portfolio_recalculation_dates(
        portfolio.uuid
    )
    if not dates:
        return
    start_date = min(dates)
    recalculate_portfolio_statistics_from_a_date(
        portfolio_id, start_date.strftime(settings.DATE_STR_FORMAT)
    )


@app.task(
    name='recalculate_all_portfolio_statistics_task',
    routing_key=settings.PORTFOLIO_ROUTING_KEY,
    soft_time_limit=5 * 60,
)
def recalculate_all_portfolios_statistics():
    for portfolio in Portfolio.objects.all():
        if (
            redis_db.llen(
                statistics_management.get_portfolio_statistics_recalculation_redis_key(
                    portfolio.uuid
                )
            )
            > 0
        ):
            recalculate_portfolio_statistics.delay(portfolio.id)
