import datetime
import logging

from django.conf import settings
from django.utils import timezone

from actions.models import BaseAction, ActionTypeChoice
from balance.models import BalanceChange
from core.celery_config import app
from core.redis import redis_db
from portfolios import statistics_management
from portfolios.functions import get_portfolio_derivative_actions
from portfolios.models import PortfolioStatistics, Portfolio
from portfolios.portfolio_analyzer import PortfolioPerformanceAnalyzer
from receivables.models import Receivable
from securities.models import SecurityChange
from units.models import UnitsChange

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

    PortfolioStatistics.objects.update_or_create(
        portfolio=analyzer.portfolio,
        date=date,
        defaults={
            'units': analyzer.nav_calculator.units,
            'total_nav': analyzer.nav_calculator.total_nav,
            'total_nav_minus_commission': analyzer.nav_calculator.total_nav,
            'aum': analyzer.nav_calculator.aum,
            'aum_minus_commission': analyzer.nav_calculator.aum_minus_commission,
            'value_of_stocks': analyzer.nav_calculator.value_of_stocks,
            'value_of_derivatives': analyzer.nav_calculator.value_of_derivatives,
            'value_of_receivables': analyzer.nav_calculator.value_of_receivables,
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
def recalculate_portfolio_statistics_from_a_date(portfolio_id, start_date_str):
    start_date = datetime.datetime.strptime(
        start_date_str, settings.DATE_STR_FORMAT
    ).date()
    portfolio = Portfolio.objects.get(id=portfolio_id)
    day = start_date
    today = timezone.now().date()
    derivative_actions = get_portfolio_derivative_actions(portfolio)
    receivables = Receivable.objects.filter(portfolio=portfolio).select_related(
        'checkout_and_deposit', 'checkout_and_withdrawal'
    )
    derivatives_security_changes = (
        SecurityChange.objects.filter(
            PortfolioPerformanceAnalyzer.OPTION_QUERY_FILTER,
            portfolio=portfolio,
        )
        .select_related('security')
        .order_by('datetime')
    )
    stock_security_changes = (
        SecurityChange.objects.exclude(PortfolioPerformanceAnalyzer.OPTION_QUERY_FILTER)
        .filter(
            portfolio=portfolio,
        )
        .select_related('security')
        .order_by('datetime')
    )
    cash_flow_actions = list(
        BaseAction.objects.filter(
            portfolio=portfolio,
            action_type__in=[
                ActionTypeChoice.WITHDRAWAL,
                ActionTypeChoice.DEPOSIT,
                ActionTypeChoice.SECURITY_WITHDRAWAL,
                ActionTypeChoice.SECURITY_DEPOSIT,
                ActionTypeChoice.CHECKOUT_AND_WITHDRAWAL,
            ],
        ).select_related(
            'withdrawal',
            'deposit',
            'securitywithdrawal',
            'securitywithdrawal__security',
            'securitydeposit',
            'securitydeposit__security',
            'checkoutandwithdrawal',
            'checkoutandwithdrawal__receivable',
        )
    )
    balance_changes = BalanceChange.objects.filter(portfolio=portfolio).order_by()
    unit_changes = UnitsChange.objects.filter(portfolio=portfolio)
    while day <= today:
        logger.info((today - day).days)
        analyzer = PortfolioPerformanceAnalyzer(
            portfolio,
            day,
            derivative_actions=derivative_actions,
            receivables=receivables,
            derivatives_security_changes=derivatives_security_changes,
            stock_security_changes=stock_security_changes,
            balance_changes=balance_changes,
            unit_changes=unit_changes,
            cash_flow_actions=cash_flow_actions,
        )

        PortfolioStatistics.objects.update_or_create(
            portfolio=analyzer.portfolio,
            date=day,
            defaults={
                'units': analyzer.nav_calculator.units,
                'total_nav': analyzer.nav_calculator.total_nav,
                'total_nav_minus_commission': analyzer.nav_calculator.total_nav,
                'aum': analyzer.nav_calculator.aum,
                'aum_minus_commission': analyzer.nav_calculator.aum_minus_commission,
                'value_of_stocks': analyzer.nav_calculator.value_of_stocks,
                'value_of_derivatives': analyzer.nav_calculator.value_of_derivatives,
                'value_of_receivables': analyzer.nav_calculator.value_of_receivables,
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
            },
        )
        day += datetime.timedelta(days=1)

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
