import datetime

import pytest

from securities.analyzer.concrete_analyzers import PortfolioSecurityAnalyzer
from securities.analyzer.repository.mongo import (
    PortfolioSecurityAnalyzerMongoRepository,
)


class TestSecurityPerformanceMongoRepository:
    @pytest.mark.django_db()
    def test_snapshotExists_versionDoesNotMatch_snapshotIsNotMatched(
        self, single_portfolio, determined_security
    ):
        analyzer = PortfolioSecurityAnalyzer(
            target_datetime=datetime.datetime(
                2024, 10, 10, 10, 10, 10, tzinfo=datetime.timezone.utc
            ),
            security=determined_security,
            portfolio=single_portfolio,
            update_snapshot=True,
            rehydrated_at=single_portfolio.get_min_rehydration_datetime(),
        )
        analyzer.calculate_all()

        assert analyzer.security_performance.dps == 0
        snapshots_rehydrated_at = single_portfolio.get_min_rehydration_datetime()
        snapshot_repo = PortfolioSecurityAnalyzerMongoRepository()

        latest_snapshot_before_modification = (
            snapshot_repo.get_all_latest_snapshots_of_a_portfolio(
                portfolio=single_portfolio,
                min_rehydration_datetime=snapshots_rehydrated_at,
                target_date=datetime.datetime(
                    2024, 10, 10, 10, 10, 10, tzinfo=datetime.timezone.utc
                ).date(),
            )
        )
        assert latest_snapshot_before_modification is not None

        latest_snapshot = list(snapshot_repo.collection.find())[-1]
        snapshot_repo.collection.find_one_and_update(
            {'_id': latest_snapshot['_id']}, {'$unset': {'version': ''}}
        )

        latest_snapshot = snapshot_repo.get_all_latest_snapshots_of_a_portfolio(
            portfolio=single_portfolio,
            min_rehydration_datetime=snapshots_rehydrated_at,
            target_date=datetime.datetime(
                2024, 10, 10, 10, 10, 10, tzinfo=datetime.timezone.utc
            ).date(),
        )
        assert not latest_snapshot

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
            rehydrated_at=single_portfolio.get_min_rehydration_datetime(),
        )
        analyzer.calculate_all()

        snapshot_repo = PortfolioSecurityAnalyzerMongoRepository()
        latest_snapshot = list(snapshot_repo.collection.find())[-1]
        snapshot_repo.collection.find_one_and_update(
            {'_id': latest_snapshot['_id']}, {'$set': {'version': 0.5}}
        )

        latest_matched_snapshot = snapshot_repo.get_all_latest_snapshots_of_a_portfolio(
            portfolio=single_portfolio,
            target_date=datetime.datetime(
                2024, 10, 10, 10, 10, 10, tzinfo=datetime.timezone.utc
            ).date(),
            min_rehydration_datetime=single_portfolio.get_min_rehydration_datetime(),
        )
        assert not latest_matched_snapshot
