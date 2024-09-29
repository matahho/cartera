import datetime
import pytest
from action_importers.ddn.appliers.base_meeting_applier import BaseMeetingApplier
from actions.buys.models import Buy
from actions.models import ActorChoice
from actions.sales.models import Sale


@pytest.fixture
def ddn_imported_actions(ddn_import_request, ddn_securities):
    Buy.objects.create_with_explicit_actor(
        volume=10_000,
        inoperative_price=2_000,
        total_value=2_000 * 10_000,
        security=ddn_securities[0],
        datetime=datetime.datetime(2023, 1, 2, 0, 0, 0),
        portfolio=ddn_import_request.portfolio,
        tracing_number=ddn_import_request.uuid,
        actor=ActorChoice.DDN_IMPORTER,
    )
    Buy.objects.create_with_explicit_actor(
        volume=10_000,
        inoperative_price=2_000,
        total_value=2_000 * 10_000,
        security=ddn_securities[1],
        datetime=datetime.datetime(2023, 1, 3, 0, 0, 0),
        portfolio=ddn_import_request.portfolio,
        tracing_number=ddn_import_request.uuid,
        actor=ActorChoice.DDN_IMPORTER,
    )
    Sale.objects.create_with_explicit_actor(
        portfolio=ddn_import_request.portfolio,
        security=ddn_securities[1],
        datetime=datetime.datetime(2023, 1, 1, 0, 0, 0),
        volume=10,
        inoperative_price=90,
        total_value=10 * 90,
        uuid='892dccda-12a5-2e8e-8b16-a3d64a9bf3db',
        tracing_number=ddn_import_request.uuid,
        actor=ActorChoice.DDN_IMPORTER,
    )


class TestDDNBaseMeetingsApplier:
    @pytest.mark.django_db()
    def test_someDDNTradesExists_tryToFindFirstActionDate_returnCorrectly(
        self, ddn_import_request, ddn_imported_actions
    ):
        first_action_date = BaseMeetingApplier(ddn_import_request)._find_start_date()
        assert first_action_date == datetime.date(2023, 1, 1)

    @pytest.mark.django_db()
    def test_someDDNTradesExists_tryToGetAllImportedSecurities_returnCorrectly(
        self, ddn_import_request, ddn_imported_actions, ddn_securities
    ):
        list_of_imported_securities = BaseMeetingApplier(
            ddn_import_request
        )._find_imported_securities()
        assert len(list_of_imported_securities) == 2
        assert ddn_securities[0] in list_of_imported_securities
        assert ddn_securities[1] in list_of_imported_securities
        assert ddn_securities[2] not in list_of_imported_securities

    @pytest.mark.django_db()
    def test_noDDNTradesExists_tryToGetAllImportedSecurities_returnNothing(
        self, ddn_import_request, ddn_securities
    ):
        list_of_imported_securities = BaseMeetingApplier(
            ddn_import_request
        )._find_imported_securities()
        assert len(list_of_imported_securities) == 0
