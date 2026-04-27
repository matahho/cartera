import datetime
from unittest import mock
import pytest
from action_importers.meeting_appliers.dps_applier import DPSApplier
from actions.buys.models import Buy
from actions.dps.models import DPS
from actions.models import ActorChoice


@mock.patch(
    'action_importers.meeting_appliers.base_meeting_applier.BaseMeetingApplier._get_meetings_from_core_api'
)
class TestDPSHandler:
    @pytest.mark.django_db()
    def test_ddnTradesCreated_createCorrespondingDPS_createCorrectly(
        self, mocked_dps_data, ddn_securities, single_portfolio, dps_data_from_core
    ):
        mocked_dps_data.return_value = dps_data_from_core

        buy_action = Buy.objects.create_manual(
            volume=10_000,
            inoperative_price=2_000,
            total_value=2_000 * 10_000,
            security=ddn_securities[0],
            datetime=datetime.datetime(2023, 1, 1, 0, 0, 0),
            portfolio=single_portfolio,
        )

        DPSApplier(
            portfolio=single_portfolio,
            securities=ddn_securities[:1],
            start_date=buy_action.datetime.date(),
            actor=ActorChoice.ANOTHER_ACTION_SIDE_EFFECT,
            tracing_number=buy_action.uuid,
        ).apply()
        assert DPS.objects.count() == 1
        dps_ = DPS.objects.first()
        assert dps_.actor == ActorChoice.ANOTHER_ACTION_SIDE_EFFECT
        assert dps_.tracing_number == str(buy_action.uuid)

    @pytest.mark.django_db()
    def test_actionWithMeetingSideEffectExists_coreReturnDPSWithDateLessThanStartDate_noDPSCreated(
        self, mocked_dps_data, ddn_securities, single_portfolio, dps_data_from_core
    ):
        mocked_dps_data.return_value = dps_data_from_core

        buy_action = Buy.objects.create_manual(
            volume=10_000,
            inoperative_price=2_000,
            total_value=2_000 * 10_000,
            security=ddn_securities[0],
            datetime=datetime.datetime(2023, 1, 1, 0, 0, 0),
            portfolio=single_portfolio,
        )

        DPSApplier(
            portfolio=single_portfolio,
            securities=ddn_securities[:1],
            start_date=datetime.date(2024, 1, 1),
            actor=ActorChoice.ANOTHER_ACTION_SIDE_EFFECT,
            tracing_number=buy_action.uuid,
        ).apply()
        assert not DPS.objects.exists()
