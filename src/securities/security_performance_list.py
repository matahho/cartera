from portfolios.calculation_contexts.portfolio_calculation_context import (
    CalculationContext,
)
from securities.analyzer.concrete_analyzers import PortfolioSecurityAnalyzer
from securities.analyzer.repository.mongo import (
    PortfolioSecurityAnalyzerMongoRepository,
)
from securities.repository import SecurityRepository
from securities.security_aggregation import SecurityAggregation


def get_all_security_performances_of_a_portfolio(
    portfolio, target_datetime, include_sold
):
    owned_stocks_dict = SecurityAggregation.get_tradable_and_non_tradable_stocks_of_a_portfolio_for_a_datetime(
        datetime=target_datetime,
        portfolio=portfolio,
        include_sold=include_sold,
    )
    owned_security_list = SecurityRepository().get_many_by_id(owned_stocks_dict.keys())

    owned_security_objs = {item.enigma_id: item for item in owned_security_list}
    (
        snapshot_dict,
        snapshots_rehydrated_at,
    ) = _get_snapshots_and_min_rehydration_datetime(portfolio, target_datetime)

    security_performances = []
    securities_without_up_to_date_snapshot_map = {}
    for enigma_id, security in owned_security_objs.items():
        snapshot = snapshot_dict.get(enigma_id)
        if not snapshot:
            securities_without_up_to_date_snapshot_map[enigma_id] = security
        else:
            performance = snapshot
            security_performances.append(performance)

    if securities_without_up_to_date_snapshot_map:
        calculation_context = CalculationContext(
            portfolio=portfolio,
            target_datetime=target_datetime,
        )
        for enigma_id, security in securities_without_up_to_date_snapshot_map.items():
            analyzer = PortfolioSecurityAnalyzer(
                target_datetime=target_datetime,
                security=security,
                portfolio=portfolio,
                calculation_context=calculation_context,
                update_snapshot=True,
                rehydrated_at=snapshots_rehydrated_at,
            )
            performance = analyzer.calculate_all()
            security_performances.append(performance)

    return security_performances


def get_all_option_performances_of_a_portfolio(
    portfolio, target_datetime, include_sold
):
    owned_options = (
        SecurityAggregation.get_volume_of_options_of_a_portfolio_for_a_datetime(
            datetime=target_datetime,
            portfolio=portfolio,
            include_sold=include_sold,
        )
    )
    owned_security_list = SecurityRepository().get_many_by_id(owned_options.keys())

    owned_security_objs = {item.enigma_id: item for item in owned_security_list}
    (
        snapshot_dict,
        snapshots_rehydrated_at,
    ) = _get_snapshots_and_min_rehydration_datetime(portfolio, target_datetime)

    security_performances = []
    securities_without_up_to_date_snapshot_map = {}
    for enigma_id, security in owned_security_objs.items():
        snapshot = snapshot_dict.get(enigma_id)
        if not snapshot:
            securities_without_up_to_date_snapshot_map[enigma_id] = security
        else:
            performance = snapshot
            security_performances.append(performance)

    if securities_without_up_to_date_snapshot_map:
        calculation_context = CalculationContext(
            portfolio=portfolio,
            target_datetime=target_datetime,
        )

        for enigma_id, security in securities_without_up_to_date_snapshot_map.items():
            analyzer = PortfolioSecurityAnalyzer(
                target_datetime=target_datetime,
                security=security,
                portfolio=portfolio,
                calculation_context=calculation_context,
                update_snapshot=True,
                rehydrated_at=snapshots_rehydrated_at,
            )
            performance = analyzer.calculate_all()
            security_performances.append(performance)

    return security_performances


def _get_snapshots_and_min_rehydration_datetime(portfolio, target_datetime):
    snapshots_rehydrated_at = portfolio.get_min_rehydration_datetime()
    snapshots_dict = PortfolioSecurityAnalyzerMongoRepository().get_all_latest_snapshots_of_a_portfolio(
        target_date=target_datetime.date(),
        min_rehydration_datetime=snapshots_rehydrated_at,
        portfolio=portfolio,
    )

    return snapshots_dict, snapshots_rehydrated_at
