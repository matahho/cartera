from securities.analyzer.concrete_analyzers import PortfolioSecurityAnalyzer
from securities.models import SecurityAggregation
from securities.models.security_performance_with_datetime import (
    SecurityPerformanceWithDateTime,
)


def get_security_performance_for_a_datetime(
    portfolio,
    security_with_trade_market,
    datetime,
    snapshot=None,
    snapshots_rehydrated_at=None,
    total_spent=None,
    tradable_volume=None,
    non_tradable_volume=None,
    base_actions_qs=None,
    sales=None,
    update_snapshot=False,
):
    aggregation_for_a_date = SecurityAggregation(
        portfolio=portfolio,
        security=security_with_trade_market,
        total_tradable_volume=(
            tradable_volume
            if tradable_volume is not None
            else SecurityAggregation.get_total_tradable_shares_count_for_a_datetime(
                security_with_trade_market,
                {'datetime__lte': datetime, 'portfolio': portfolio},
            )
        ),
        total_non_tradable_volume=(
            non_tradable_volume
            if non_tradable_volume is not None
            else SecurityAggregation.get_total_non_tradable_shares_count_for_a_datetime(
                security_with_trade_market,
                {'datetime__lte': datetime, 'portfolio': portfolio},
            )
        ),
    )

    analyzer = PortfolioSecurityAnalyzer(
        target_datetime=datetime,
        security=aggregation_for_a_date.security,
        portfolio=aggregation_for_a_date.portfolio,
        snapshot=snapshot,
        snapshots_rehydrated_at=snapshots_rehydrated_at,
        base_actions_qs=base_actions_qs,
        update_snapshot=update_snapshot,
        sales=sales,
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
    performance.set_security_with_trade_market(security_with_trade_market)
    performance.set_required_data(
        datetime, dps=analyzer.dps, investment_yield=analyzer.investment_yield
    )
    if total_spent is not None:
        performance.set_total_spent(total_spent)
    return performance
