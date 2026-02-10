import datetime
import logging

from django.conf import settings
from django.db.models import Prefetch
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
from securities.models import SecurityChange, SecurityMarketChangeLog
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
            'total_nav_minus_commission': analyzer.nav_calculator.total_nav_minus_commission,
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
def recalculate_portfolio_statistics_from_a_date(portfolio_id, start_date_str):
    from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
    from securities.utils import get_security_sales_dict_of_a_portfolio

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
    derivative_actions_all = get_portfolio_derivative_actions(portfolio)
    all_receivables = Receivable.objects.filter(portfolio=portfolio).select_related(
        'checkout_and_deposit', 'checkout_and_withdrawal'
    )
    sales_dict = get_security_sales_dict_of_a_portfolio(
        portfolio=portfolio,
        target_datetime=timezone.now(),
    )
    all_derivatives_security_changes = list(
        SecurityChange.objects.filter(
            PortfolioPerformanceAnalyzer.OPTION_QUERY_FILTER,
            portfolio=portfolio,
        )
        .select_related('security')
        .order_by('datetime')
    )
    all_stock_security_changes = list(
        SecurityChange.objects.exclude(PortfolioPerformanceAnalyzer.OPTION_QUERY_FILTER)
        .filter(portfolio=portfolio)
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
        )
        .select_related(
            'withdrawal',
            'deposit',
            'securitywithdrawal',
            'securitywithdrawal__security',
            'securitywithdrawal__security__fund_detail',
            'securitywithdrawal__security__underwrite_detail',
            'securitydeposit',
            'securitydeposit__security',
            'securitydeposit__security__fund_detail',
            'securitydeposit__security__underwrite_detail',
            'checkoutandwithdrawal',
            'checkoutandwithdrawal__receivable',
            'checkoutandwithdrawal__receivable__causal_action',
            'checkoutandwithdrawal__receivable__causal_action__dps',
            'checkoutandwithdrawal__receivable__causal_action__stockrightdismissal',
        )
        .prefetch_related(
            Prefetch(
                'securitydeposit__security__market_change_logs',
                queryset=SecurityMarketChangeLog.objects.order_by(
                    'security_id', '-date'
                ),
                to_attr='trade_markets',
            ),
            Prefetch(
                'securitywithdrawal__security__market_change_logs',
                queryset=SecurityMarketChangeLog.objects.order_by(
                    'security_id', '-date'
                ),
                to_attr='trade_markets',
            ),
        )
    )
    all_cash_flow_actions = list(cash_flow_actions)
    all_balance_changes = list(
        BalanceChange.objects.filter(portfolio=portfolio).order_by()
    )
    all_unit_changes = list(UnitsChange.objects.filter(portfolio=portfolio))

    while day <= today:
        logger.info((today - day).days)
        target_dt = get_timezone_adjusted_max_datetime_of_a_date(day)

        derivative_actions_for_day = [
            derivative_action
            for derivative_action in derivative_actions_all
            if derivative_action.datetime <= target_dt
        ]
        receivables_for_day = [r for r in all_receivables if r.datetime <= target_dt]
        derivatives_security_changes_for_day = [
            derivative_security_change
            for derivative_security_change in all_derivatives_security_changes
            if derivative_security_change.datetime <= target_dt
        ]
        stock_security_changes_for_day = [
            stock_security_change
            for stock_security_change in all_stock_security_changes
            if stock_security_change.datetime <= target_dt
        ]
        cash_flow_actions_for_day = [
            cash_flow_action
            for cash_flow_action in all_cash_flow_actions
            if cash_flow_action.datetime <= target_dt
        ]
        balance_changes_for_day = [
            balance_change
            for balance_change in all_balance_changes
            if balance_change.datetime <= target_dt
        ]
        unit_changes_for_day = [
            unit_change
            for unit_change in all_unit_changes
            if unit_change.datetime <= target_dt
        ]

        analyzer = PortfolioPerformanceAnalyzer(
            portfolio,
            day,
            derivative_actions=derivative_actions_for_day,
            receivables=receivables_for_day,
            derivatives_security_changes=derivatives_security_changes_for_day,
            stock_security_changes=stock_security_changes_for_day,
            balance_changes=balance_changes_for_day,
            unit_changes=unit_changes_for_day,
            cash_flow_actions=cash_flow_actions_for_day,
            security_sales_dict=sales_dict,
        )
        PortfolioStatistics.objects.update_or_create(
            portfolio=analyzer.portfolio,
            date=day,
            defaults={
                'units': analyzer.nav_calculator.units,
                'total_nav': analyzer.nav_calculator.total_nav,
                'total_nav_minus_commission': analyzer.nav_calculator.total_nav_minus_commission,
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
                'average_capital': analyzer.average_capital,
                'fiscal_year_twrr': analyzer.fiscal_year_twrr,
                'fiscal_year_mwrr': analyzer.fiscal_year_mwrr,
                'fiscal_year_gain': analyzer.fiscal_year_gain,
            },
        )
        day += datetime.timedelta(days=1)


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
