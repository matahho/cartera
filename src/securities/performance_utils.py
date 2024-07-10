from securities.analyzer import SecurityAnalyzer
from securities.models import SecurityAggregation, SecurityPerformance


def get_security_performance_for_a_datetime(portfolio, security, datetime):
    aggregation_for_a_date = SecurityAggregation(
        portfolio=portfolio,
        security=security,
        total_tradable_volume=SecurityAggregation.get_total_tradable_shares_count_for_a_datetime(
            security, datetime, portfolio
        ),
        total_non_tradable_volume=SecurityAggregation.get_total_non_tradable_shares_count_for_a_datetime(
            security, datetime, portfolio
        ),
    )

    analyzer = SecurityAnalyzer(
        target_datetime=datetime,
        security=aggregation_for_a_date.security,
        filter_kwargs={'portfolio': aggregation_for_a_date.portfolio},
    )
    analyzer.calculate_all()
    return SecurityPerformance(
        cost=analyzer.cost,
        sold_value=analyzer.sold_value,
        sold_volume=analyzer.sold_volume,
        security_aggregation=aggregation_for_a_date,
        datetime=datetime,
    )
