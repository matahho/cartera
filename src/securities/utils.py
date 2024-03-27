from securities.analyzer import SecurityAnalyzer
from securities.exceptions import (
    NotStockRightSecurityError,
    OriginalSecurityDoesNotExistsError,
    InvalidSecurityIDError,
)
from securities.models import Security, SecurityAggregation, SecurityPerformance


def get_original_security_of_a_stock_right(security):
    if not is_stock_right_security(security):
        raise NotStockRightSecurityError
    original_security_symbol = security.symbol[:-1]
    original_security = Security.objects.filter(symbol=original_security_symbol).first()
    if not original_security:
        raise OriginalSecurityDoesNotExistsError
    return original_security


def is_stock_right_security(security):
    return security.symbol.endswith('ح')


def validate_stock_right_security_id(security_id):
    stock_right_security = Security.objects.filter(enigma_id=security_id).first()
    if not stock_right_security:
        raise InvalidSecurityIDError
    if not is_stock_right_security(stock_right_security):
        raise NotStockRightSecurityError
    return stock_right_security


def get_security_performance_for_a_datetime(portfolio, security, datetime):
    aggregation_for_a_date = SecurityAggregation(
        portfolio=portfolio,
        security=security,
        total_tradable_volume=SecurityAggregation.get_total_tradable_share_counts_for_a_date(
            security, datetime, portfolio
        ),
        total_non_tradable_volume=SecurityAggregation.get_total_non_tradable_share_counts_for_a_date(
            security, datetime, portfolio
        ),
    )

    analyzer = SecurityAnalyzer(
        target_datetime=datetime,
        security=aggregation_for_a_date.security,
        portfolio=aggregation_for_a_date.portfolio,
    )
    analyzer.calculate_all()
    return SecurityPerformance(
        cost=analyzer.cost,
        sold_value=analyzer.sold_value,
        sold_volume=analyzer.sold_volume,
        security_aggregation=aggregation_for_a_date,
        datetime=datetime,
    )
