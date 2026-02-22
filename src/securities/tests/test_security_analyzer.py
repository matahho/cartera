import datetime
from unittest import mock

import pytest
from django.utils import timezone

from actions.buys.models import Buy
from actions.capital_raise.models import CapitalRaise
from actions.cost_amendments.models import CostAmendment
from actions.dps.models import DPS
from actions.investment_yields.models import InvestmentYield
from actions.option_settlements.models import OptionSettlement
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit
from actions.security_withdrawals.models import SecurityWithdrawal
from actions.stock_right_dismissals.models import StockRightDismissal
from actions.stock_right_usages.models import StockRightUsage
from securities.analyzer.concrete_analyzers import PortfolioSecurityAnalyzer
from securities.analyzer.repository.mongo import (
    PortfolioSecurityAnalyzerMongoRepository,
)
from securities.analyzer.strategies.option_strategy import OptionStrategy
from securities.analyzer.strategies.stock_right_strategy import StockRightStrategy
from securities.models.option_details import OptionTypeChoices
from securities.visitors import OptionPerformanceActionVisitor
from securities.visitors.stock_right_performance import (
    StockRightPerformanceActionVisitor,
)


@pytest.fixture
def option_performance_actions(put_security_900, single_portfolio, determined_security):
    Buy.objects.create_manual(
        datetime=timezone.now(),
        inoperative_price=100,
        volume=200,
        total_value=100 * 200,
        security=put_security_900,
        portfolio=single_portfolio,
    )
    Sale.objects.create_manual(
        datetime=timezone.now(),
        inoperative_price=100,
        volume=100,
        total_value=100 * 100,
        security=put_security_900,
        portfolio=single_portfolio,
    )
    OptionSettlement.objects.create_manual(
        portfolio=single_portfolio,
        security=put_security_900,
        underlying_asset=determined_security,
        strike_price=900,
        underlying_asset_price=800,
        cash_settlement_volume=20,
        physical_settlement_volume=20,
        dismissed_volume=20,
        contract_size=1000,
        option_type=OptionTypeChoices.CALL,
        datetime=timezone.now(),
    )
    SecurityDeposit.objects.create_manual(
        portfolio=single_portfolio,
        security=put_security_900,
        deposit_price=50,
        deposit_volume=100,
        total_paid_amount=100 * 50,
        issuance_nav_per_unit=100,
        datetime=timezone.now(),
    ),
    SecurityWithdrawal.objects.create_manual(
        portfolio=single_portfolio,
        security=put_security_900,
        withdrawal_price=50,
        withdrawal_volume=50,
        redemption_nav_per_unit=100,
        datetime=timezone.now(),
    )
    CostAmendment.objects.create_manual(
        portfolio=single_portfolio,
        security=put_security_900,
        change_amount=-1000,
        datetime=timezone.now(),
    )
    CostAmendment.objects.create_manual(
        portfolio=single_portfolio,
        security=put_security_900,
        change_amount=500,
        datetime=timezone.now(),
    )


@pytest.fixture
def stock_right_performance_actions(
    stock_right_security_with_original_security, single_portfolio, determined_security
):
    Buy.objects.create_manual(
        datetime=timezone.now(),
        inoperative_price=5000,
        volume=200,
        total_value=5000 * 200,
        security=determined_security,
        portfolio=single_portfolio,
    )
    Buy.objects.create_manual(
        datetime=timezone.now(),
        inoperative_price=100,
        volume=200,
        total_value=100 * 200,
        security=stock_right_security_with_original_security,
        portfolio=single_portfolio,
    )
    Sale.objects.create_manual(
        datetime=timezone.now(),
        inoperative_price=100,
        volume=100,
        total_value=100 * 100,
        security=stock_right_security_with_original_security,
        portfolio=single_portfolio,
    )
    CapitalRaise.objects.create_manual(
        portfolio=single_portfolio,
        security=determined_security,
        datetime=timezone.now(),
        capital_before_raise=100_000,
        market_cap_before_raise=100_000,
        outsiders_equity_amount=100_000,
        share_premium_amount=0,
        stock_right_security=stock_right_security_with_original_security,
        owned_shares_count_before_raise=200,
    )
    StockRightUsage.objects.create_manual(
        portfolio=single_portfolio,
        stock_right_security=stock_right_security_with_original_security,
        original_security=determined_security,
        used_volume=40,
        datetime=timezone.now(),
    )
    StockRightDismissal.objects.create_manual(
        portfolio=single_portfolio,
        stock_right_security=stock_right_security_with_original_security,
        dismissed_volume=60,
        datetime=timezone.now(),
        total_receivable_amount=200,
    )
    CostAmendment.objects.create_manual(
        portfolio=single_portfolio,
        security=stock_right_security_with_original_security,
        change_amount=2000,
        datetime=timezone.now(),
    )
    CostAmendment.objects.create_manual(
        portfolio=single_portfolio,
        security=stock_right_security_with_original_security,
        change_amount=-1000,
        datetime=timezone.now(),
    )


class TestSecurityAnalyzer:
    def setup_method(self, method):
        repo = PortfolioSecurityAnalyzerMongoRepository()
        repo.collection.drop()

    @pytest.mark.django_db()
    def test_optionSecurityExists_optionSecurityGotPassedToSecurityAnalyzer_performanceStrategyRetreivedCorrectly(
        self, option_performance_actions, put_security_900, single_portfolio
    ):
        analyzer = PortfolioSecurityAnalyzer(
            target_datetime=timezone.now(),
            security=put_security_900,
            portfolio=single_portfolio,
            update_snapshot=True,
        )
        analyzer.calculate_all()
        assert isinstance(analyzer._security_performance_strategy, OptionStrategy)

    @pytest.mark.django_db()
    def test_optionSecurityExists_optionSecurityGotPassedToSecurityAnalyzer_performanceVisitorRetreivedCorrectly(
        self, option_performance_actions, put_security_900, single_portfolio
    ):
        analyzer = PortfolioSecurityAnalyzer(
            target_datetime=timezone.now(),
            security=put_security_900,
            portfolio=single_portfolio,
            update_snapshot=True,
        )
        analyzer._prepare_snapshot()
        analyzer._prepare_performance_strategy()
        assert isinstance(
            analyzer._security_performance_strategy.get_performance_visitor(),
            OptionPerformanceActionVisitor,
        )

    @pytest.mark.django_db()
    def test_someActionsExist_optionSecurityGotPassedToSecurityAnalyzer_optionStrategyCalculateAllCorrectly(
        self, option_performance_actions, put_security_900, single_portfolio
    ):
        analyzer = PortfolioSecurityAnalyzer(
            target_datetime=timezone.now(),
            security=put_security_900,
            portfolio=single_portfolio,
            update_snapshot=True,
        )

        analyzer.calculate_all()
        assert int(analyzer.cost) == int((20000 - 10000 - 6000 + 5000) * (9 / 14)) - 500
        assert analyzer.volume == 200 - 100 - 60 + 100 - 50
        assert analyzer.sold_value == 12500
        assert analyzer.sold_volume == 100 + 50

    @pytest.mark.django_db()
    def test_stockRightSecurityExists_stockRightSecurityPassedToSecurityAnalyzer_performanceStrategyRetreivedCorrectly(
        self,
        single_portfolio,
        stock_right_security_with_original_security,
        stock_right_performance_actions,
    ):
        analyzer = PortfolioSecurityAnalyzer(
            target_datetime=timezone.now(),
            security=stock_right_security_with_original_security,
            portfolio=single_portfolio,
            update_snapshot=True,
        )
        analyzer.calculate_all()
        assert isinstance(analyzer._security_performance_strategy, StockRightStrategy)

    @pytest.mark.django_db()
    def test_stockRightSecurityExists_stockRightSecurityPassedToSecurityAnalyzer_performanceVisitorRetreivedCorrectly(
        self,
        option_performance_actions,
        stock_right_security_with_original_security,
        single_portfolio,
    ):
        analyzer = PortfolioSecurityAnalyzer(
            target_datetime=timezone.now(),
            security=stock_right_security_with_original_security,
            portfolio=single_portfolio,
            update_snapshot=True,
        )
        analyzer._prepare_snapshot()
        analyzer._prepare_performance_strategy()
        assert isinstance(
            analyzer._security_performance_strategy.get_performance_visitor(),
            StockRightPerformanceActionVisitor,
        )

    @pytest.mark.django_db()
    def test_someActionsExist_stockRightSecurityGotPassedToSecurityAnalyzer_stockRightStrategyCalculateAllCorrectly(
        self,
        stock_right_performance_actions,
        stock_right_security_with_original_security,
        single_portfolio,
    ):
        analyzer = PortfolioSecurityAnalyzer(
            target_datetime=timezone.now(),
            security=stock_right_security_with_original_security,
            portfolio=single_portfolio,
            update_snapshot=True,
        )

        analyzer.calculate_all()
        assert int(analyzer.cost) == int((2000 * 200 + 100 * 100) * 2 / 3) + 1_000
        assert analyzer.volume == 200 - 100 + 200 - 40 - 60
        assert analyzer.sold_value == 10_000
        assert analyzer.sold_volume == 100

    @pytest.mark.django_db()
    def test_someActionsExist_stockRightSecurityGotPassedToSecurityAnalyzer_stockRightStrategyCalculateAllCorrectly2(
        self,
        determined_security,
        stock_right_security_with_original_security,
        single_portfolio,
    ):
        Buy.objects.create_manual(
            datetime=timezone.now(),
            inoperative_price=5000,
            volume=1,
            total_value=5000,
            security=determined_security,
            portfolio=single_portfolio,
        )
        CapitalRaise.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            datetime=timezone.now(),
            capital_before_raise=100_000,
            market_cap_before_raise=100_000,
            outsiders_equity_amount=100_000,
            share_premium_amount=0,
            stock_right_security=stock_right_security_with_original_security,
            owned_shares_count_before_raise=1,
        )
        right_analyzer = PortfolioSecurityAnalyzer(
            target_datetime=timezone.now(),
            security=stock_right_security_with_original_security,
            portfolio=single_portfolio,
            update_snapshot=True,
        )

        right_analyzer.calculate_all()

        stock_analyzer = PortfolioSecurityAnalyzer(
            target_datetime=timezone.now(),
            security=determined_security,
            portfolio=single_portfolio,
            update_snapshot=True,
        )
        stock_analyzer.calculate_all()
        assert int(right_analyzer.cost) == 2000
        assert int(stock_analyzer.cost) == 3000
        StockRightUsage.objects.create_manual(
            portfolio=single_portfolio,
            stock_right_security=stock_right_security_with_original_security,
            original_security=determined_security,
            used_volume=1,
            datetime=timezone.now(),
        )
        stock_analyzer = PortfolioSecurityAnalyzer(
            target_datetime=timezone.now(),
            security=determined_security,
            portfolio=single_portfolio,
            update_snapshot=True,
        )
        stock_analyzer.calculate_all()

        assert stock_analyzer.cost == 6000
        assert stock_analyzer.volume == 2

    @pytest.mark.django_db()
    def test_stockRightHasBeenBought_analazerCalledOnOriginalSecurity_purchaseCostIncludedInTheCostOfStockRightUsage(
        self,
        stock_right_security_with_original_security,
        determined_security,
        single_portfolio,
    ):
        analyzer = PortfolioSecurityAnalyzer(
            security=determined_security,
            target_datetime=timezone.now(),
            portfolio=single_portfolio,
            update_snapshot=True,
        )
        analyzer.calculate_all()
        assert analyzer.cost == 0
        assert analyzer.volume == 0

        buy = Buy.objects.create_manual(
            portfolio=single_portfolio,
            volume=2000,
            inoperative_price=2000,
            total_value=2000 * 2000,
            security=stock_right_security_with_original_security,
            datetime=datetime.datetime(2024, 1, 1, 10, 10, 10),
        )
        stock_right_usage = StockRightUsage.objects.create_manual(
            original_security=determined_security,
            stock_right_security=stock_right_security_with_original_security,
            used_volume=1000,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2024, 1, 2, 10, 10, 10),
        )

        analyzer = PortfolioSecurityAnalyzer(
            security=determined_security,
            target_datetime=timezone.now(),
            portfolio=single_portfolio,
            update_snapshot=True,
        )
        analyzer.calculate_all()

        assert analyzer.volume == stock_right_usage.used_volume
        assert analyzer.cost != abs(stock_right_usage.get_balance_change_amount())
        assert analyzer.cost == abs(stock_right_usage.get_balance_change_amount()) + (
            buy.total_value / 2
        )

    @mock.patch(
        'django.utils.timezone.now',
        lambda: datetime.datetime(
            2024, 10, 10, 10, 10, 10, tzinfo=datetime.timezone.utc
        ),
    )
    @mock.patch(
        'model_utils.fields.AutoLastModifiedField.pre_save',
        lambda self, obj, add: datetime.datetime(
            2024, 10, 10, 10, 10, 10, tzinfo=datetime.timezone.utc
        ),
    )
    @pytest.mark.django_db()
    def test_securityExists_securityAnalyzerCalledWithoutPreviousSnapshot_snapshotSavedCorrectly(
        self, put_security_900, single_portfolio, determined_security, snapshot
    ):
        Buy.objects.create_manual(
            datetime=datetime.datetime(
                2024, 10, 1, 10, 10, 10, tzinfo=datetime.timezone.utc
            ),
            inoperative_price=100,
            volume=200,
            total_value=100 * 200,
            security=put_security_900,
            portfolio=single_portfolio,
        )
        Sale.objects.create_manual(
            datetime=datetime.datetime(
                2024, 10, 2, 10, 10, 10, tzinfo=datetime.timezone.utc
            ),
            inoperative_price=100,
            volume=100,
            total_value=100 * 100,
            security=put_security_900,
            portfolio=single_portfolio,
        )
        OptionSettlement.objects.create_manual(
            portfolio=single_portfolio,
            security=put_security_900,
            underlying_asset=determined_security,
            strike_price=900,
            underlying_asset_price=800,
            cash_settlement_volume=20,
            physical_settlement_volume=20,
            dismissed_volume=20,
            contract_size=1000,
            option_type=OptionTypeChoices.CALL,
            datetime=datetime.datetime(
                2024, 10, 9, 10, 10, 10, tzinfo=datetime.timezone.utc
            ),
        )
        DPS.objects.create_manual(
            portfolio=single_portfolio,
            datetime=datetime.datetime(2024, 10, 10, 10, 10, 10),
            dividend_per_share=1000,
            security=determined_security,
            share_count=100,
        )
        analyzer = PortfolioSecurityAnalyzer(
            target_datetime=timezone.now(),
            security=put_security_900,
            portfolio=single_portfolio,
            update_snapshot=True,
        )
        analyzer.calculate_all()

        snapshot_repo = PortfolioSecurityAnalyzerMongoRepository()
        analyzer_snapshot = snapshot_repo.collection.find_one()
        analyzer_snapshot.pop('_id')
        assert analyzer_snapshot.pop('portfolioId') == single_portfolio.id
        snapshot.assert_match(analyzer_snapshot)

    @mock.patch(
        'django.utils.timezone.now',
        lambda: datetime.datetime(
            2024, 10, 10, 10, 10, 10, tzinfo=datetime.timezone.utc
        ),
    )
    @mock.patch(
        'model_utils.fields.AutoLastModifiedField.pre_save',
        lambda self, obj, add: datetime.datetime(
            2024, 10, 10, 10, 10, 10, tzinfo=datetime.timezone.utc
        ),
    )
    @pytest.mark.django_db()
    def test_securityExists_securityAnalyzerCalledWithoutPreviousSnapshot_snapshotSavedCorrectly2(
        self, single_portfolio, determined_security, snapshot
    ):
        Buy.objects.create_manual(
            datetime=datetime.datetime(
                2024, 10, 1, 10, 10, 10, tzinfo=datetime.timezone.utc
            ),
            inoperative_price=100,
            volume=200,
            total_value=100 * 200,
            security=determined_security,
            portfolio=single_portfolio,
        )
        Sale.objects.create_manual(
            datetime=datetime.datetime(
                2024, 10, 2, 10, 10, 10, tzinfo=datetime.timezone.utc
            ),
            inoperative_price=100,
            volume=100,
            total_value=100 * 100,
            security=determined_security,
            portfolio=single_portfolio,
        )
        DPS.objects.create_manual(
            portfolio=single_portfolio,
            datetime=datetime.datetime(2024, 10, 9, 10, 10, 10),
            dividend_per_share=1000,
            security=determined_security,
            share_count=100,
        )
        analyzer = PortfolioSecurityAnalyzer(
            target_datetime=timezone.now(),
            security=determined_security,
            portfolio=single_portfolio,
            update_snapshot=True,
        )
        analyzer.calculate_all()
        assert analyzer.dps == 100 * 1000

        snapshot_repo = PortfolioSecurityAnalyzerMongoRepository()
        analyzer_snapshot = snapshot_repo.collection.find_one()
        analyzer_snapshot.pop('_id')
        assert analyzer_snapshot.pop('portfolioId') == single_portfolio.id
        snapshot.assert_match(analyzer_snapshot)

    @mock.patch(
        'django.utils.timezone.now',
        lambda: datetime.datetime(
            2024, 10, 15, 10, 10, 10, tzinfo=datetime.timezone.utc
        ),
    )
    @pytest.mark.django_db()
    def test_snapshotExists_securityAnalyzerCalled_newDataCalculatedCorrectly(
        self, put_security_900, single_portfolio, determined_security, snapshot
    ):
        Buy.objects.create_manual(
            datetime=datetime.datetime(
                2024, 10, 1, 10, 10, 10, tzinfo=datetime.timezone.utc
            ),
            created=datetime.datetime(
                2024, 10, 1, 10, 10, 10, tzinfo=datetime.timezone.utc
            ),
            inoperative_price=100,
            volume=200,
            total_value=100 * 200,
            security=put_security_900,
            portfolio=single_portfolio,
        )
        Sale.objects.create_manual(
            datetime=datetime.datetime(
                2024, 10, 2, 10, 10, 10, tzinfo=datetime.timezone.utc
            ),
            created=datetime.datetime(
                2024, 10, 2, 10, 10, 10, tzinfo=datetime.timezone.utc
            ),
            inoperative_price=100,
            volume=100,
            total_value=100 * 100,
            security=put_security_900,
            portfolio=single_portfolio,
        )
        OptionSettlement.objects.create_manual(
            portfolio=single_portfolio,
            security=put_security_900,
            underlying_asset=determined_security,
            strike_price=900,
            underlying_asset_price=800,
            cash_settlement_volume=20,
            physical_settlement_volume=20,
            dismissed_volume=20,
            contract_size=1000,
            option_type=OptionTypeChoices.CALL,
            datetime=datetime.datetime(
                2024, 10, 9, 10, 10, 10, tzinfo=datetime.timezone.utc
            ),
            created=datetime.datetime(
                2024, 10, 9, 10, 10, 10, tzinfo=datetime.timezone.utc
            ),
        )
        DPS.objects.create_manual(
            portfolio=single_portfolio,
            datetime=datetime.datetime(
                2024, 10, 10, 10, 10, 10, tzinfo=datetime.timezone.utc
            ),
            dividend_per_share=1000,
            security=determined_security,
            share_count=100,
        )
        analyzer = PortfolioSecurityAnalyzer(
            target_datetime=datetime.datetime(
                2024, 10, 10, 10, 10, 10, tzinfo=datetime.timezone.utc
            ),
            security=put_security_900,
            portfolio=single_portfolio,
            update_snapshot=True,
        )
        analyzer.calculate_all()

        Buy.objects.create_manual(
            datetime=datetime.datetime(
                2024, 10, 14, 10, 10, 10, tzinfo=datetime.timezone.utc
            ),
            created=datetime.datetime(
                2024, 10, 14, 10, 10, 10, tzinfo=datetime.timezone.utc
            ),
            inoperative_price=100,
            volume=200,
            total_value=100 * 200,
            security=put_security_900,
            portfolio=single_portfolio,
        )

        analyzer = PortfolioSecurityAnalyzer(
            target_datetime=timezone.now(),
            security=put_security_900,
            portfolio=single_portfolio,
            update_snapshot=True,
        )
        analyzer.calculate_all()

        assert analyzer.cost == 24000
        assert analyzer.volume == 240

        snapshot_repo = PortfolioSecurityAnalyzerMongoRepository()
        analyzer_snapshots = snapshot_repo.collection.find()
        data = []
        for item in analyzer_snapshots:
            item.pop('_id')
            assert item.pop('portfolioId') == single_portfolio.id
            data.append(item)
        snapshot.assert_match(data)

    @pytest.mark.django_db()
    def test_snapshotExists_dpsFieldIsNotInSnapShotAndVersionDoesNotMatch_snapshotIsNotMatched(
        self, single_portfolio, determined_security
    ):
        analyzer = PortfolioSecurityAnalyzer(
            target_datetime=datetime.datetime(
                2024, 10, 10, 10, 10, 10, tzinfo=datetime.timezone.utc
            ),
            security=determined_security,
            portfolio=single_portfolio,
            update_snapshot=True,
        )
        analyzer.calculate_all()

        assert analyzer.dps == 0
        snapshots_rehydrated_at = single_portfolio.get_min_rehydration_datetime()
        snapshot_repo = PortfolioSecurityAnalyzerMongoRepository()

        latest_snapshot_before_modification = snapshot_repo.get_latest_snapshot(
            security=determined_security,
            portfolio=single_portfolio,
            min_rehydration_datetime=snapshots_rehydrated_at,
            max_datetime=datetime.datetime(
                2024, 10, 10, 10, 10, 10, tzinfo=datetime.timezone.utc
            ),
        )
        assert latest_snapshot_before_modification is not None

        latest_snapshot = list(snapshot_repo.collection.find())[-1]
        snapshot_repo.collection.find_one_and_update(
            {'_id': latest_snapshot['_id']}, {'$unset': {'dps': '', 'version': ''}}
        )

        latest_snapshot = snapshot_repo.get_latest_snapshot(
            security=determined_security,
            portfolio=single_portfolio,
            min_rehydration_datetime=snapshots_rehydrated_at,
            max_datetime=datetime.datetime(
                2024, 10, 10, 10, 10, 10, tzinfo=datetime.timezone.utc
            ),
        )
        assert latest_snapshot is None

    @pytest.mark.django_db()
    def test_snapshotExists_versionFieldIsNotSetInSnapShot_snapshotIsNotMatched(
        self, single_portfolio, determined_security
    ):
        analyzer = PortfolioSecurityAnalyzer(
            target_datetime=datetime.datetime(
                2024, 10, 10, 10, 10, 10, tzinfo=datetime.timezone.utc
            ),
            security=determined_security,
            portfolio=single_portfolio,
            update_snapshot=True,
        )
        analyzer.calculate_all()

        snapshot_repo = PortfolioSecurityAnalyzerMongoRepository()
        latest_snapshot = list(snapshot_repo.collection.find())[-1]
        snapshot_repo.collection.find_one_and_update(
            {'_id': latest_snapshot['_id']}, {'$unset': {'version': ''}}
        )

        latest_matched_snapshot = snapshot_repo.get_latest_snapshot(
            security=determined_security,
            portfolio=single_portfolio,
            max_datetime=datetime.datetime(
                2024, 10, 10, 10, 10, 10, tzinfo=datetime.timezone.utc
            ),
            min_rehydration_datetime=single_portfolio.get_min_rehydration_datetime(),
        )
        assert latest_matched_snapshot is None

    @pytest.mark.django_db()
    def test_snapshotExists_versionFieldIsOldInSnapShot_snapshotIsNotMatched(
        self, single_portfolio, determined_security
    ):
        analyzer = PortfolioSecurityAnalyzer(
            target_datetime=datetime.datetime(
                2024, 10, 10, 10, 10, 10, tzinfo=datetime.timezone.utc
            ),
            security=determined_security,
            portfolio=single_portfolio,
            update_snapshot=True,
        )
        analyzer.calculate_all()

        snapshot_repo = PortfolioSecurityAnalyzerMongoRepository()
        latest_snapshot = list(snapshot_repo.collection.find())[-1]
        snapshot_repo.collection.find_one_and_update(
            {'_id': latest_snapshot['_id']}, {'$set': {'version': 0.5}}
        )

        latest_matched_snapshot = snapshot_repo.get_latest_snapshot(
            security=determined_security,
            portfolio=single_portfolio,
            max_datetime=datetime.datetime(
                2024, 10, 10, 10, 10, 10, tzinfo=datetime.timezone.utc
            ),
            min_rehydration_datetime=single_portfolio.get_min_rehydration_datetime(),
        )
        assert latest_matched_snapshot is None

    @pytest.mark.django_db()
    def test_aSnapshotExistsForYesterday_aNewDPSActionAfterExisitingSnapshotHasHappended_newSnapshotIsCreated(
        self, single_portfolio, determined_security
    ):
        Buy.objects.create_manual(
            datetime=datetime.datetime(
                2024, 10, 9, 10, 10, 10, tzinfo=datetime.timezone.utc
            ),
            created=datetime.datetime(
                2024, 10, 9, 10, 10, 10, tzinfo=datetime.timezone.utc
            ),
            inoperative_price=100,
            volume=200,
            total_value=100 * 200,
            security=determined_security,
            portfolio=single_portfolio,
        )
        analyzer = PortfolioSecurityAnalyzer(
            target_datetime=datetime.datetime(
                2024, 10, 10, 10, 10, 10, tzinfo=datetime.timezone.utc
            ),
            security=determined_security,
            portfolio=single_portfolio,
            update_snapshot=True,
        )
        analyzer.calculate_all()

        assert analyzer.dps == 0

        DPS.objects.create_manual(
            dividend_per_share=1_000,
            portfolio=single_portfolio,
            datetime=datetime.datetime(
                2024, 10, 11, 10, 0, 0, tzinfo=datetime.timezone.utc
            ),
            payday=datetime.date(2024, 10, 11),
            security=determined_security,
            share_count=100,
        )

        new_analyzer = PortfolioSecurityAnalyzer(
            target_datetime=datetime.datetime(
                2024, 10, 13, 10, 10, 10, tzinfo=datetime.timezone.utc
            ),
            security=determined_security,
            portfolio=single_portfolio,
            update_snapshot=True,
        )
        new_analyzer.calculate_all()
        assert DPS.objects.count() == 1
        assert new_analyzer.dps == 100 * 1000

    @pytest.mark.django_db()
    def test_aSnapshotExistsForYesterday_aNewInvestmentYieldActionAfterExisitingSnapshotHasHappended_newSnapshotIsCreated(  # NoQA
        self, single_portfolio, fund_security, snapshot
    ):
        Buy.objects.create_manual(
            datetime=datetime.datetime(
                2024, 10, 9, 10, 10, 10, tzinfo=datetime.timezone.utc
            ),
            created=datetime.datetime(
                2024, 10, 9, 10, 10, 10, tzinfo=datetime.timezone.utc
            ),
            inoperative_price=100,
            volume=200,
            total_value=100 * 200,
            security=fund_security,
            portfolio=single_portfolio,
        )
        analyzer = PortfolioSecurityAnalyzer(
            target_datetime=datetime.datetime(
                2024, 10, 10, 10, 10, 10, tzinfo=datetime.timezone.utc
            ),
            security=fund_security,
            portfolio=single_portfolio,
            update_snapshot=True,
        )
        analyzer.calculate_all()

        assert analyzer.dps == 0

        InvestmentYield.objects.create_manual(
            portfolio=single_portfolio,
            security=fund_security,
            datetime=datetime.datetime(2024, 10, 11, 10, 10, 10),
            total_value=81_000_000,
            uuid='5b2ce62c-8431-4f28-be44-a8174fbf6d18',
        ),

        new_analyzer = PortfolioSecurityAnalyzer(
            target_datetime=datetime.datetime(
                2024, 10, 13, 10, 10, 10, tzinfo=datetime.timezone.utc
            ),
            security=fund_security,
            portfolio=single_portfolio,
            update_snapshot=True,
        )
        new_analyzer.calculate_all()
        assert InvestmentYield.objects.count() == 1

        snapshot_repo = PortfolioSecurityAnalyzerMongoRepository()
        analyzer_snapshots = snapshot_repo.collection.find()
        data = []
        for item in analyzer_snapshots:
            item.pop('_id')
            item.pop('rehydratedAt')
            assert item.pop('portfolioId') == single_portfolio.id
            data.append(item)
        snapshot.assert_match(data)
