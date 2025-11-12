from unittest import mock

import pytest
from django.utils import timezone

from securities.models import SecurityChange, SecurityAggregation


@pytest.fixture(autouse=True)
def mocked_security_change_on_commit():
    with mock.patch(
        'securities.models.security_change.transaction.on_commit', new=lambda fn: fn()
    ) as _fixture:
        yield _fixture


class TestSecurityAggregationTask:
    @pytest.mark.django_db()
    @mock.patch(
        'securities.tasks.security_aggregation_tasks.update_security_aggregation_task.delay'
    )
    def test_emptyPortfolio_securityChangeCreated_securityAggregationTaskCalled(
        self, mocked_task, single_portfolio, securities, dummy_action
    ):
        SecurityChange.objects.create(
            portfolio=single_portfolio,
            volume_change=10,
            security=securities[0],
            action=dummy_action,
            datetime=timezone.now(),
        )

        mocked_task.assert_called()

    @pytest.mark.django_db()
    def test_emptyPortfolio_securityChangeCreated_securityAggregationCalculatedCorrectly(
        self, single_portfolio, securities, dummy_action
    ):
        SecurityChange.objects.create(
            portfolio=single_portfolio,
            volume_change=10,
            security=securities[0],
            action=dummy_action,
            datetime=timezone.now(),
        )

        aggregation = SecurityAggregation.objects.get(
            portfolio=single_portfolio, security=securities[0]
        )
        assert aggregation.total_tradable_volume == 10

    @pytest.mark.django_db()
    def test_emptyPortfolio_multipleSecurityChangeCreated_securityAggregationCalculatedCorrectly(
        self, single_portfolio, securities, dummy_action
    ):
        SecurityChange.objects.create(
            portfolio=single_portfolio,
            volume_change=10,
            security=securities[0],
            action=dummy_action,
            datetime=timezone.now(),
        )
        SecurityChange.objects.create(
            portfolio=single_portfolio,
            volume_change=-5,
            security=securities[0],
            action=dummy_action,
            datetime=timezone.now(),
        )

        aggregation = SecurityAggregation.objects.get(
            portfolio=single_portfolio, security=securities[0]
        )
        assert aggregation.total_tradable_volume == 5

    @pytest.mark.django_db()
    def test_securityChangeExists_deleteSecurityChange_securityAggregationDeleted(
        self, single_portfolio, securities, dummy_action
    ):
        SecurityChange.objects.create(
            portfolio=single_portfolio,
            volume_change=10,
            security=securities[0],
            action=dummy_action,
            datetime=timezone.now(),
        )
        assert SecurityChange.objects.count() == 1

        aggregation = SecurityAggregation.objects.get(
            portfolio=single_portfolio, security=securities[0]
        )
        assert aggregation.total_tradable_volume == 10
        SecurityChange.objects.first().delete()

        assert SecurityAggregation.objects.count() == 0

    @pytest.mark.django_db()
    def test_emptyPortfolioExists_multipleSecurityChangeCreated_securityAggregationCalculatedNonTradablesCorrectly(
        self, single_portfolio, securities, dummy_action
    ):
        SecurityChange.objects.create(
            portfolio=single_portfolio,
            volume_change=20,
            security=securities[0],
            action=dummy_action,
            datetime=timezone.now(),
        )
        SecurityChange.objects.create(
            portfolio=single_portfolio,
            volume_change=-5,
            security=securities[0],
            action=dummy_action,
            datetime=timezone.now(),
        )
        SecurityChange.objects.create(
            portfolio=single_portfolio,
            volume_change=3,
            is_tradable=False,
            security=securities[0],
            action=dummy_action,
            datetime=timezone.now(),
        )

        aggregation = SecurityAggregation.objects.get(
            portfolio=single_portfolio, security=securities[0]
        )
        assert aggregation.total_tradable_volume == 15
        assert aggregation.total_non_tradable_volume == 3
