import datetime
from unittest import mock

import pytest

from action_importers.ddn.appliers.capital_raise_registration_applier import (
    CapitalRaiseRegistrationApplier,
)
from actions.buys.models import Buy
from actions.capital_raise.models import CapitalRaise, CapitalRaiseRegistration
from actions.models import ActorChoice


@mock.patch(
    'action_importers.ddn.appliers.base_meeting_applier.BaseMeetingApplier._get_meetings_from_core_api'
)
class TestDDNCapitalRaiseRegistrationHandler:
    def mocked_capital_raise_registration_data_from_core(self, securities):
        return [
            {
                'security_id': securities[0].enigma_id,
                'registration_date': str(datetime.date(2023, 1, 2)),
                'license_id': 'a-trace-num',
            }
        ]

    @pytest.mark.django_db()
    def test_actionsImportedByDDNImporter_capitalRaiseRegistrationCalled_CorrespondingCapitalRaiseRegistratinsCreated(
        self,
        mocked_capital_raise_registration_data,
        ddn_import_request,
        ddn_securities,
        buy,
        single_portfolio,
    ):
        ddn_import_request.apply_capital_raise = True
        mocked_capital_raise_registration_data.return_value = (
            self.mocked_capital_raise_registration_data_from_core(ddn_securities)
        )
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=ddn_securities[0],
            inoperative_price=100,
            volume=100,
            total_value=100 * 100,
            datetime='2022-10-10 12:00:00',
        )
        CapitalRaise.objects.create_manual(
            security=ddn_securities[0],
            portfolio=ddn_import_request.portfolio,
            capital_before_raise=10_000_000_000,
            market_cap_before_raise=10_000_000_000,
            accumulated_profit_amount=10_000_000_000,
            datetime=datetime.datetime(2023, 1, 1),
        )

        CapitalRaiseRegistrationApplier(ddn_import_request).execute()
        assert CapitalRaiseRegistration.objects.count() == 1
        crr = CapitalRaiseRegistration.objects.first()
        assert crr.actor == ActorChoice.DDN_IMPORTER
        assert crr.tracing_number == str(ddn_import_request.uuid)

    @pytest.mark.django_db()
    def test_portfolioNotOwingAnyCaptialRaise_capitalRaiseRegistrationCalled_noCapitalRaiseRegistrationCreated(
        self, mocked_capital_raise_registration_data, ddn_import_request, ddn_securities
    ):
        ddn_import_request.apply_capital_raise = True
        mocked_capital_raise_registration_data.return_value = (
            self.mocked_capital_raise_registration_data_from_core(ddn_securities)
        )

        CapitalRaiseRegistrationApplier(ddn_import_request).execute()
        assert CapitalRaiseRegistration.objects.count() == 0

    @pytest.mark.django_db()
    def test_portfolioOwnSomeSecurityWithoutCaptialRaise_callCapitalRaiseRegistration_noCapitalRaiseRegistrationCreated(
        self, mocked_capital_raise_registration_data, ddn_import_request, ddn_securities
    ):
        ddn_import_request.apply_capital_raise = True
        mocked_capital_raise_registration_data.return_value = (
            self.mocked_capital_raise_registration_data_from_core(ddn_securities)
        )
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

        CapitalRaiseRegistrationApplier(ddn_import_request).execute()
        assert CapitalRaiseRegistration.objects.count() == 0
