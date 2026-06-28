import datetime

from django.utils import timezone

from portfolios.models import PortfolioStatistics
from portfolios.portfolio_analyzer import PortfolioPerformanceAnalyzer
from securities.price_v2 import Price
from securities.security_aggregation import SecurityAggregation


def calculate_filtered_performance_chart(
    portfolio,
    filtered_context,
    start_date=None,
    end_date=None,
):
    today = timezone.now().date()
    end_date = min(end_date or today, today)
    chart_baseline_date = filtered_context.portfolio_start_datetime.date()
    if start_date and start_date > chart_baseline_date:
        start_date = start_date
        chart_baseline_date = start_date - datetime.timedelta(days=1)
        if start_date > end_date:
            raise ValueError('End date cannot be before start date')
    day = chart_baseline_date
    all_time_owned_securities = (
        SecurityAggregation.get_all_time_owned_securities_of_a_portfolio(portfolio)
    )
    price = Price()
    price.clear_prefetched_close_price_cache()
    price.prewarm_close_price_cache(
        security_enigma_ids=[item.enigma_id for item in all_time_owned_securities],
        start_date=filtered_context.portfolio_start_datetime.date(),
        end_date=end_date,
    )
    performances = []
    while day <= end_date:
        analyzer = PortfolioPerformanceAnalyzer(
            portfolio,
            day,
            filtered_context,
        )
        analyzer.mwrr = analyzer.calculate_mwrr()
        analyzer.twrr = analyzer.calculate_twrr()
        analyzer.average_capital = analyzer.calculate_average_capital()
        analyzer.average_capital = analyzer.calculate_average_capital()
        performances.append(
            PortfolioStatistics(
                portfolio=analyzer.portfolio,
                date=day,
                units=analyzer.nav_components.units,
                total_nav=analyzer.nav_components.total_nav,
                total_nav_minus_commission=analyzer.nav_components.total_nav_minus_commission,
                twrr=analyzer.twrr,
                mwrr=analyzer.mwrr,
                aum=analyzer.nav_components.aum,
                aum_minus_commission=analyzer.nav_components.aum_minus_commission,
                average_capital=analyzer.average_capital,
            )
        )
        day += datetime.timedelta(days=1)
    base_line_performance = performances[0] if performances else None
    return base_line_performance, performances[1:]
