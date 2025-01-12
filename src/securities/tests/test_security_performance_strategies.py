import pytest
from django.utils import timezone

from actions.buys.models import Buy
from actions.capital_raise.models import CapitalRaise
from actions.option_settlements.models import OptionSettlement
from actions.sales.models import Sale
from actions.stock_right_usages.models import StockRightUsage
from actions.denied_stock_right_usages.models import DeniedStockRightUsage

from securities.analyzer.strategies.option_strategy import OptionStrategy
from securities.analyzer.strategies.security_strategy import SecurityStrategy
from securities.analyzer.strategies.stock_right_strategy import StockRightStrategy
from securities.models.option_details import OptionTypeChoices


class TestSecurityStrategy:
    @pytest.mark.django_db()
    def test_someActionExist_getQuerysetFromSecurityStrategyCalled_allActionReturnedTruly(
        self, determined_security, single_portfolio, put_security_900
    ):
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            volume=2000,
            inoperative_price=900,
            total_value=2000 * 900,
            security=determined_security,
            datetime=timezone.now() - timezone.timedelta(days=2),
        )
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            volume=2000,
            inoperative_price=2000,
            total_value=2000 * 2000,
            security=determined_security,
            datetime=timezone.now() - timezone.timedelta(days=1),
        )
        OptionSettlement.objects.create_manual(
            portfolio=single_portfolio,
            security=put_security_900,
            underlying_asset=determined_security,
            strike_price=900,
            underlying_asset_price=700,
            cash_settlement_volume=100,
            physical_settlement_volume=200,
            dismissed_volume=30,
            contract_size=1000,
            option_type=OptionTypeChoices.CALL,
            datetime=timezone.now() - timezone.timedelta(days=1),
            uuid='5b2ce62c-8431-4f28-be44-a8174fbf2d18',
        ),

        security_strategy = SecurityStrategy(
            security=determined_security,
            target_datetime=timezone.now(),
            filter_kwargs={'portfolio': single_portfolio},
        )
        actions = security_strategy.get_queryset(
            start_datetime=timezone.now() - timezone.timedelta(days=100)
        )
        assert len(actions) == 3
        assert isinstance(actions[0], Sale)
        assert isinstance(actions[1], Buy)
        assert isinstance(actions[2], OptionSettlement)

    @pytest.mark.django_db()
    def test_noActionExist_getQuerysetFromSecurityStrategyCalled_noActionGotReturned(
        self, determined_security, single_portfolio
    ):
        security_strategy = SecurityStrategy(
            security=determined_security,
            target_datetime=timezone.now(),
            filter_kwargs={'portfolio': single_portfolio},
        )
        actions = security_strategy.get_queryset(
            start_datetime=timezone.now() - timezone.timedelta(days=100)
        )
        assert actions == []

    @pytest.mark.django_db()
    def test_someActionsExists_noLastOpenedPositionDateProvided_noActionGotReturned(
        self, all_actions, single_portfolio, determined_security
    ):
        security_strategy = SecurityStrategy(
            security=determined_security,
            target_datetime=timezone.now(),
            filter_kwargs={'portfolio': single_portfolio},
        )
        actions = security_strategy.get_queryset(None)
        assert actions == []


class TestOptionStrategy:
    @pytest.mark.django_db()
    def test_someActionExist_getQuerysetFromOptionStrategyCalled_allActionReturnedTruly(
        self, determined_security, single_portfolio, put_security_900
    ):
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            volume=2000,
            inoperative_price=900,
            total_value=2000 * 900,
            security=put_security_900,
            datetime=timezone.now() - timezone.timedelta(days=3),
        )
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            volume=2000,
            inoperative_price=2000,
            total_value=2000 * 2000,
            security=put_security_900,
            datetime=timezone.now() - timezone.timedelta(days=2),
        )
        OptionSettlement.objects.create_manual(
            portfolio=single_portfolio,
            security=put_security_900,
            underlying_asset=determined_security,
            strike_price=900,
            underlying_asset_price=700,
            cash_settlement_volume=100,
            physical_settlement_volume=200,
            dismissed_volume=30,
            contract_size=1000,
            option_type=OptionTypeChoices.CALL,
            datetime=timezone.now() - timezone.timedelta(days=1),
            uuid='5b2ce62c-8431-4f28-be44-a8174fbf2d18',
        ),

        option_strategy = OptionStrategy(
            security=put_security_900,
            target_datetime=timezone.now(),
            filter_kwargs={'portfolio': single_portfolio},
        )
        actions = option_strategy.get_queryset(
            start_datetime=timezone.now() - timezone.timedelta(days=100)
        )
        assert len(actions) == 3
        assert isinstance(actions[0], Sale)
        assert isinstance(actions[1], Buy)
        assert isinstance(actions[2], OptionSettlement)

    @pytest.mark.django_db()
    def test_noActionExist_getQuerysetFromOptionStrategyCalled_noActionGotReturned(
        self, put_security_900, single_portfolio
    ):
        option_strategy = OptionStrategy(
            security=put_security_900,
            target_datetime=timezone.now(),
            filter_kwargs={'portfolio': single_portfolio},
        )
        actions = option_strategy.get_queryset(
            start_datetime=timezone.now() - timezone.timedelta(days=100)
        )
        assert actions == []

    @pytest.mark.django_db()
    def test_someActionsExists_noLastOpenedPositionDateProvided_noActionGotReturned(
        self, all_actions, single_portfolio, put_security_900
    ):
        option_strategy = OptionStrategy(
            security=put_security_900,
            target_datetime=timezone.now(),
            filter_kwargs={'portfolio': single_portfolio},
        )
        actions = option_strategy.get_queryset(None)
        assert actions == []


class TestStockRightStrategy:
    @pytest.mark.django_db()
    def test_someActionExist_getQuerysetFromOptionStrategyCalled_allActionReturnedTruly(
        self,
        determined_security,
        single_portfolio,
        stock_right_security_with_original_security,
    ):
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            volume=2000,
            inoperative_price=2000,
            total_value=2000 * 2000,
            security=stock_right_security_with_original_security,
            datetime=timezone.now() - timezone.timedelta(days=7),
        )
        CapitalRaise.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            stock_right_security=stock_right_security_with_original_security,
            market_cap_before_raise=300_000,
            capital_before_raise=100_000,
            outsiders_equity_amount=50_000,
            retained_earnings_amount=50_000,
            datetime=timezone.now() - timezone.timedelta(days=5),
            owned_shares_count_before_raise=2000,
        )
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            volume=2000,
            inoperative_price=900,
            total_value=2000 * 900,
            security=stock_right_security_with_original_security,
            datetime=timezone.now() - timezone.timedelta(days=4),
        )
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            volume=2000,
            inoperative_price=2000,
            total_value=2000 * 2000,
            security=stock_right_security_with_original_security,
            datetime=timezone.now() - timezone.timedelta(days=3),
        )
        StockRightUsage.objects.create_manual(
            portfolio=single_portfolio,
            stock_right_security=stock_right_security_with_original_security,
            original_security=determined_security,
            used_volume=3,
            datetime=timezone.now() - timezone.timedelta(days=2),
            uuid='292dccda-12a5-4e8e-8b16-a3d64a9bf3db',
        )
        DeniedStockRightUsage.objects.create_manual(
            portfolio=single_portfolio,
            stock_right_security=stock_right_security_with_original_security,
            original_security=determined_security,
            used_volume=3,
            datetime=timezone.now() - timezone.timedelta(days=1),
            uuid='bbab364a-cec1-48b3-93bb-af7fc276a9f1',
        ),

        stock_right_strategy = StockRightStrategy(
            security=stock_right_security_with_original_security,
            target_datetime=timezone.now(),
            filter_kwargs={'portfolio': single_portfolio},
        )
        actions = stock_right_strategy.get_queryset(
            start_datetime=timezone.now() - timezone.timedelta(days=100)
        )
        assert len(actions) == 6
        assert isinstance(actions[0], Buy)
        assert isinstance(actions[1], CapitalRaise)
        assert isinstance(actions[2], Sale)
        assert isinstance(actions[3], Buy)
        assert isinstance(actions[4], StockRightUsage)
        assert isinstance(actions[5], DeniedStockRightUsage)

    @pytest.mark.django_db()
    def test_noActionExist_getQuerysetFromSecurityStrategyCalled_noActionGotReturned(
        self, stock_right_security_with_original_security, single_portfolio
    ):
        stock_right_strategy = StockRightStrategy(
            security=stock_right_security_with_original_security,
            target_datetime=timezone.now(),
            filter_kwargs={'portfolio': single_portfolio},
        )
        actions = stock_right_strategy.get_queryset(
            start_datetime=timezone.now() - timezone.timedelta(days=100)
        )
        assert actions == []

    @pytest.mark.django_db()
    def test_someActionsExists_noLastOpenedPositionDateProvided_noActionGotReturned(
        self, all_actions, single_portfolio, stock_right_security_with_original_security
    ):
        stock_right_strategy = StockRightStrategy(
            security=stock_right_security_with_original_security,
            target_datetime=timezone.now(),
            filter_kwargs={'portfolio': single_portfolio},
        )
        actions = stock_right_strategy.get_queryset(None)
        assert actions == []
