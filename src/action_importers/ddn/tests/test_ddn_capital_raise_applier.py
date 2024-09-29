from unittest import mock
import pytest
import datetime
from action_importers.ddn.appliers.capital_raise_applier import (
    CapitalRaiseApplier,
)
from actions.buys.models import Buy
from actions.capital_raise.models import CapitalRaise
from actions.models import ActorChoice


@mock.patch(
    'action_importers.ddn.appliers.base_meeting_applier.BaseMeetingApplier._get_meetings_from_core_api'
)
class TestDDNCapitalRaiseImporter:
    @pytest.mark.django_db()
    def test_portfolioOwingSomeSecurities_createCorrespondingCapitalRaise_oneCreateCorrectly(
        self,
        mocked_capital_raises_data,
        capital_raise_data_from_core,
        ddn_import_request,
        ddn_securities,
    ):
        ddn_import_request.apply_capital_raise = True

        mocked_capital_raises_data.return_value = capital_raise_data_from_core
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

        cr_importer = CapitalRaiseApplier(ddn_import_request)
        cr_importer.execute()
        assert CapitalRaise.objects.count() == 1
        cr = CapitalRaise.objects.first()
        assert cr.actor == ActorChoice.DDN_IMPORTER
        assert cr.tracing_number == str(ddn_import_request.uuid)

    @pytest.mark.django_db()
    def test_portfolioOwingSomeSecurities_createCorrespondingCapitalRaises_allCreateCorrectly(
        self,
        mocked_capital_raises_data,
        capital_raise_data_from_core,
        ddn_import_request,
        ddn_securities,
    ):
        ddn_import_request.apply_capital_raise = True

        mocked_capital_raises_data.return_value = capital_raise_data_from_core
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
        Buy.objects.create_with_explicit_actor(
            volume=10_000,
            inoperative_price=2_000,
            total_value=2_000 * 10_000,
            security=ddn_securities[1],
            datetime=datetime.datetime(2023, 1, 1, 0, 0, 0),
            portfolio=ddn_import_request.portfolio,
            tracing_number=ddn_import_request.uuid,
            actor=ActorChoice.DDN_IMPORTER,
        )

        cr_importer = CapitalRaiseApplier(ddn_import_request)
        cr_importer.execute()
        assert CapitalRaise.objects.count() == 2
        for cr in CapitalRaise.objects.all():
            assert cr.actor == ActorChoice.DDN_IMPORTER
            assert cr.tracing_number == str(ddn_import_request.uuid)

    @pytest.mark.django_db()
    def test_portfolioOwingNoSecurity_createCorrespondingCapitalRaise_NoCapitalRaiseCreated(
        self,
        mocked_capital_raises_data,
        capital_raise_data_from_core,
        ddn_import_request,
        ddn_securities,
    ):
        ddn_import_request.apply_capital_raise = True

        mocked_capital_raises_data.return_value = capital_raise_data_from_core
        cr_importer = CapitalRaiseApplier(ddn_import_request)
        cr_importer.execute()
        assert CapitalRaise.objects.count() == 0
