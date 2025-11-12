from securities.analyzer.concrete_analyzers import PortfolioSecurityAnalyzer
from securities.models import SecurityAggregation
from securities.models.security_performance_with_datetime import (
    SecurityPerformanceWithDateTime,
)


def get_security_performance_for_a_datetime(
    portfolio, security, datetime, snapshot=None, total_spent=None
):
    aggregation_for_a_date = SecurityAggregation(
        portfolio=portfolio,
        security=security,
        total_tradable_volume=SecurityAggregation.get_total_tradable_shares_count_for_a_datetime(
            security, {'datetime__lte': datetime, 'portfolio': portfolio}
        ),
        total_non_tradable_volume=SecurityAggregation.get_total_non_tradable_shares_count_for_a_datetime(
            security, {'datetime__lte': datetime, 'portfolio': portfolio}
        ),
    )

    analyzer = PortfolioSecurityAnalyzer(
        target_datetime=datetime,
        security=aggregation_for_a_date.security,
        portfolio=aggregation_for_a_date.portfolio,
        snapshot=snapshot,
    )
    analyzer.calculate_all()
    performance = SecurityPerformanceWithDateTime(
        cost=analyzer.cost,
        sold_value=analyzer.sold_value,
        sold_volume=analyzer.sold_volume,
        sold_value_since_start=analyzer.sold_value_since_start,
        sold_volume_since_start=analyzer.sold_volume_since_start,
        security_aggregation=aggregation_for_a_date,
    )
    performance.set_datetime(datetime)
    if total_spent is not None:
        performance.set_total_spent(total_spent)
    return performance
