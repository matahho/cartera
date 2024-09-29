import datetime
from unittest import mock
import pytest
from action_importers.ddn.ddn_handler import DDNHandler
from action_importers.ddn.appliers.dps_applier import DPSApplier
from actions.buys.models import Buy
from actions.dps.models import DPS
from actions.models import ActorChoice, BaseAction


@mock.patch(
    'action_importers.ddn.appliers.base_meeting_applier.BaseMeetingApplier._get_meetings_from_core_api'
)
class TestDPSHandler:
    def get_mocked_dividend_data(self, securities):
        return [
            {
                'security_id': securities[0].enigma_id,
                'decision_date': '2023-12-02',
                'tracing_number': '71827398127398',
                'dps': '1000',
            }
        ]

    @pytest.mark.django_db()
    def test_ddnTradesCreated_createCorrespondingDPS_createCorrectly(
        self, mocked_dps_data, ddn_securities, ddn_import_request
    ):
        ddn_import_request.apply_dps = True
        mocked_dps_data.return_value = self.get_mocked_dividend_data(ddn_securities)

        Buy.objects.create_with_explicit_actor(
            volume=10_000,
            inoperative_price=2_000,
            total_value=2_000 * 10_000,
            security=ddn_securities[0],
            datetime=datetime.datetime(2023, 1, 1, 0, 0, 0),
            portfolio=ddn_import_request.portfolio,
            tracing_number=ddn_import_request.uuid,
            actor=ActorChoice.DDN_IMPORTER,
        )

        DPSApplier(ddn_import_request).execute()
        assert DPS.objects.count() == 1
        dps_ = DPS.objects.first()
        assert dps_.actor == ActorChoice.DDN_IMPORTER
        assert dps_.tracing_number == str(ddn_import_request.uuid)

    @pytest.mark.django_db()
    def test_ddnRequestIsProcessing_failedDueToApplyDPS_noActionCreatedByDDNRequest(
        self, mocked_dps_data, ddn_securities, ddn_import_request
    ):
        ddn_import_request.apply_dps = True
        ddn_import_request.apply_capital_raise = True
        ddn_import_request.save()

        mocked_dps_data.return_value = self.get_mocked_dividend_data(ddn_securities)
        with pytest.raises(Exception):
            with mock.patch(
                'action_importers.ddn.appliers.dps_handler.'
                'DPSHandler._get_all_corresponding_data_from_core',
                side_effect=Exception,
            ):  # NOQA
                assert BaseAction.objects.count() == 0
                DDNHandler(ddn_import_request).execute()

        assert BaseAction.objects.count() == 0
