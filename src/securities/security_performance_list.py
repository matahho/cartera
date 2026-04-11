import logging

from securities.analyzer.concrete_analyzers import PortfolioSecurityAnalyzer
from securities.analyzer.repository.mongo import (
    PortfolioSecurityAnalyzerMongoRepository,
)
from securities.exceptions import InvalidActionTypeForTargetSecurity
from securities.models.security import SecurityTypeChoices
from securities.query_utils.options_query_utils import OptionQueryUtils
from securities.query_utils.stock_query_utils import StockQueryUtils
from securities.query_utils.stock_right_query_utils import StockRightQueryUtils
from securities.repository import SecurityRepository
from securities.security_aggregation import SecurityAggregation

logger = logging.getLogger('django')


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
        stock_action_map = _get_stock_action_map(
            portfolio,
            [
                sec
                for sec in securities_without_up_to_date_snapshot_map.values()
                if sec.security_type != SecurityTypeChoices.STOCK_RIGHT
            ],
            target_datetime,
        )

        stock_right_action_map = _get_stock_right_action_map(
            portfolio,
            [
                sec
                for sec in securities_without_up_to_date_snapshot_map.values()
                if sec.security_type == SecurityTypeChoices.STOCK_RIGHT
            ],
            target_datetime,
        )
        for enigma_id, security in securities_without_up_to_date_snapshot_map.items():
            if security.security_type == SecurityTypeChoices.STOCK_RIGHT:
                actions_qs = stock_right_action_map.get(security.id)
            else:
                actions_qs = stock_action_map.get(security.id)
            analyzer = PortfolioSecurityAnalyzer(
                target_datetime=target_datetime,
                security=security,
                portfolio=portfolio,
                base_actions_qs=actions_qs,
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
        option_action_map = _get_option_action_map(
            portfolio,
            [sec for sec in securities_without_up_to_date_snapshot_map.values()],
            target_datetime,
        )

        for enigma_id, security in securities_without_up_to_date_snapshot_map.items():
            actions_qs = option_action_map.get(security.id)
            analyzer = PortfolioSecurityAnalyzer(
                target_datetime=target_datetime,
                security=security,
                portfolio=portfolio,
                base_actions_qs=actions_qs,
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


def _get_stock_action_map(portfolio, stocks, target_datetime):
    stock_actions = StockQueryUtils.get_related_actions_for_a_portfolio(
        portfolio=portfolio,
        securities_with_trade_market=[
            sec
            for sec in stocks
            if sec.security_type != SecurityTypeChoices.STOCK_RIGHT
        ],
        target_datetime=target_datetime,
    )

    stock_action_map = dict()
    for item in stock_actions:
        try:
            sec = StockQueryUtils.get_related_security_of_action(item)
        except InvalidActionTypeForTargetSecurity:
            logger.warning("Invalid action for stock '%s'", item)
            continue
        if sec.id in stock_action_map:
            stock_action_map[sec.id].append(item)
        else:
            stock_action_map[sec.id] = [item]
    return stock_action_map


def _get_option_action_map(portfolio, options, target_datetime):
    option_actions = OptionQueryUtils.get_related_actions_for_a_portfolio(
        portfolio=portfolio,
        securities_with_trade_market=options,
        target_datetime=target_datetime,
    )

    option_action_map = dict()
    for item in option_actions:
        try:
            sec = StockQueryUtils.get_related_security_of_action(item)
        except InvalidActionTypeForTargetSecurity:
            logger.warning("Invalid action for stock '%s'", item)
            continue
        if sec.id in option_action_map:
            option_action_map[sec.id].append(item)
        else:
            option_action_map[sec.id] = [item]
    return option_action_map


def _get_stock_right_action_map(portfolio, stock_rights, target_datetime):
    stock_right_actions = StockRightQueryUtils.get_related_actions_for_a_portfolio(
        portfolio=portfolio,
        securities_with_trade_market=[
            sec
            for sec in stock_rights
            if sec.security_type == SecurityTypeChoices.STOCK_RIGHT
        ],
        target_datetime=target_datetime,
    )

    stock_right_action_map = dict()
    for item in stock_right_actions:
        try:
            sec = StockRightQueryUtils.get_related_security_of_action(item)
        except InvalidActionTypeForTargetSecurity:
            logger.warning(f'Invalid action for stock right {item}')
            continue
        if sec.id in stock_right_action_map:
            stock_right_action_map[sec.id].append(item)
        else:
            stock_right_action_map[sec.id] = [item]
    return stock_right_action_map
